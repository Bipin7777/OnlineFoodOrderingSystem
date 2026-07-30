from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db.models import Count, F, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from .decorators import role_required
from .forms import (
    AdminLoginForm,
    CanteenStaffLoginForm,
    CheckoutForm,
    FoodItemForm,
    OrderStatusForm,
    RegisterForm,
    StyledLoginForm,
)
from .models import Cart, CartItem, FoodItem, Order, OrderItem, Payment, User


# ---------------------------------------------------------------------------
# Public / home
# ---------------------------------------------------------------------------

def home(request):
    featured = FoodItem.objects.filter(availability=True)[:6]
    return render(request, 'canteen/home.html', {'featured': featured})


# ---------------------------------------------------------------------------
# Authentication  (FR1: registration & login)
# ---------------------------------------------------------------------------

def register(request):
    if request.user.is_authenticated:
        return redirect('canteen:home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Cart.objects.get_or_create(user=user)
            auth_login(request, user)
            messages.success(request, f'Welcome, {user.first_name or user.username}! Your account has been created.')
            return redirect('canteen:home')
    else:
        form = RegisterForm()
    return render(request, 'canteen/register.html', {'form': form})


class CanteenLoginView(LoginView):
    template_name = 'canteen/login.html'
    redirect_authenticated_user = True
    authentication_form = StyledLoginForm


class CanteenStaffLoginView(LoginView):
    """A separate sign-in page for Canteen Management (canteen staff).

    Uses CanteenStaffLoginForm, which rejects customer credentials, and
    always lands the staff member on the Staff Dashboard, from where
    they can view student/staff orders and take (accept) them.
    """
    template_name = 'canteen/staff_login.html'
    redirect_authenticated_user = False
    authentication_form = CanteenStaffLoginForm

    def get_success_url(self):
        return reverse('canteen:staff_dashboard')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.role == User.ROLE_CUSTOMER:
            auth_logout(request)
        elif request.user.is_authenticated and request.user.role in (User.ROLE_STAFF, User.ROLE_ADMIN):
            return redirect('canteen:staff_dashboard')
        return super().dispatch(request, *args, **kwargs)


class AdminLoginView(LoginView):
    """FR-admin: a separate sign-in page for Administrators only.

    Uses AdminLoginForm, which rejects credentials belonging to
    customer/staff accounts, and always lands the admin on the
    reports dashboard rather than the public home page.
    """
    template_name = 'canteen/admin_login.html'
    redirect_authenticated_user = False
    authentication_form = AdminLoginForm

    def get_success_url(self):
        return reverse('canteen:admin_reports')

    def dispatch(self, request, *args, **kwargs):
        # If someone who is already logged in (but not as an admin) hits
        # this page, log them out first so they can sign in as admin.
        if request.user.is_authenticated and request.user.role != User.ROLE_ADMIN:
            auth_logout(request)
        elif request.user.is_authenticated and request.user.role == User.ROLE_ADMIN:
            return redirect('canteen:admin_reports')
        return super().dispatch(request, *args, **kwargs)


def logout_view(request):
    auth_logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('canteen:home')


# ---------------------------------------------------------------------------
# Menu browsing & search (FR2 / FR3)
# ---------------------------------------------------------------------------

def menu_list(request):
    items = FoodItem.objects.all()
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()

    if query:
        items = items.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category:
        items = items.filter(category=category)

    context = {
        'items': items,
        'query': query,
        'category': category,
        'categories': FoodItem.CATEGORY_CHOICES,
    }
    return render(request, 'canteen/menu_list.html', context)


def food_detail(request, pk):
    item = get_object_or_404(FoodItem, pk=pk)
    return render(request, 'canteen/food_detail.html', {'item': item})


# ---------------------------------------------------------------------------
# Cart management (FR4)
# ---------------------------------------------------------------------------

def _get_or_create_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


@role_required(User.ROLE_CUSTOMER)
def cart_view(request):
    cart = _get_or_create_cart(request.user)
    return render(request, 'canteen/cart.html', {'cart': cart})


@role_required(User.ROLE_CUSTOMER)
def add_to_cart(request, pk):
    item = get_object_or_404(FoodItem, pk=pk, availability=True)
    cart = _get_or_create_cart(request.user)
    quantity = int(request.POST.get('quantity', 1)) if request.method == 'POST' else 1
    quantity = max(1, quantity)

    cart_item, created = CartItem.objects.get_or_create(cart=cart, food_item=item, defaults={'quantity': quantity})
    if not created:
        cart_item.quantity += quantity
        cart_item.save()

    messages.success(request, f'{item.name} added to your cart.')
    return redirect(request.POST.get('next') or 'canteen:menu_list')


@role_required(User.ROLE_CUSTOMER)
def update_cart_item(request, pk):
    cart_item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        if quantity <= 0:
            cart_item.delete()
            messages.info(request, 'Item removed from cart.')
        else:
            cart_item.quantity = quantity
            cart_item.save()
            messages.success(request, 'Cart updated.')
    return redirect('canteen:cart_view')


@role_required(User.ROLE_CUSTOMER)
def remove_from_cart(request, pk):
    cart_item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
    cart_item.delete()
    messages.info(request, 'Item removed from cart.')
    return redirect('canteen:cart_view')


# ---------------------------------------------------------------------------
# Checkout / place order / payment (FR5 & FR6)
# ---------------------------------------------------------------------------

@role_required(User.ROLE_CUSTOMER)
def checkout(request):
    cart = _get_or_create_cart(request.user)
    if not cart.items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('canteen:menu_list')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(user=request.user, total_amount=cart.total_amount)
            for cart_item in cart.items.select_related('food_item'):
                OrderItem.objects.create(
                    order=order,
                    food_item=cart_item.food_item,
                    food_name=cart_item.food_item.name,
                    quantity=cart_item.quantity,
                    price=cart_item.food_item.price,
                )
            method = form.cleaned_data['method']
            payment = Payment.objects.create(
                order=order,
                method=method,
                amount=order.total_amount,
                payment_status=Payment.STATUS_PAID if method == Payment.METHOD_DIGITAL else Payment.STATUS_PENDING,
            )
            if payment.payment_status == Payment.STATUS_PAID:
                payment.paid_at = timezone.now()
                payment.save(update_fields=['paid_at'])

            cart.items.all().delete()
            messages.success(request, f'Order #{order.id} placed successfully!')
            return redirect('canteen:order_detail', pk=order.id)
    else:
        form = CheckoutForm(initial={'method': Payment.METHOD_CASH})

    return render(request, 'canteen/checkout.html', {'cart': cart, 'form': form})


# ---------------------------------------------------------------------------
# Order tracking & history (FR7 / FR8)
# ---------------------------------------------------------------------------

@role_required(User.ROLE_CUSTOMER)
def order_history(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'canteen/order_history.html', {'orders': orders})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.user.role == User.ROLE_CUSTOMER and order.user_id != request.user.id:
        messages.error(request, "You can't view another customer's order.")
        return redirect('canteen:order_history')

    status_form = None
    if request.user.role in (User.ROLE_STAFF, User.ROLE_ADMIN) and request.method == 'POST':
        status_form = OrderStatusForm(request.POST, instance=order)
        if status_form.is_valid():
            status_form.save()
            messages.success(request, f'Order #{order.id} status updated to "{order.get_status_display()}".')
            return redirect('canteen:order_detail', pk=order.id)
    elif request.user.role in (User.ROLE_STAFF, User.ROLE_ADMIN):
        status_form = OrderStatusForm(instance=order)

    return render(request, 'canteen/order_detail.html', {'order': order, 'status_form': status_form})


# ---------------------------------------------------------------------------
# Canteen staff: manage menu (FR9) & manage orders (FR10)
# ---------------------------------------------------------------------------

@role_required(User.ROLE_STAFF, User.ROLE_ADMIN)
def staff_dashboard(request):
    pending_orders = Order.objects.filter(status=Order.STATUS_PENDING).count()
    todays_orders = Order.objects.filter(order_date__date=timezone.now().date()).count()
    total_items = FoodItem.objects.count()
    context = {
        'pending_orders': pending_orders,
        'todays_orders': todays_orders,
        'total_items': total_items,
    }
    return render(request, 'canteen/staff_dashboard.html', context)


@role_required(User.ROLE_STAFF, User.ROLE_ADMIN)
def staff_menu_list(request):
    items = FoodItem.objects.all()
    return render(request, 'canteen/staff_menu_list.html', {'items': items})


@role_required(User.ROLE_STAFF, User.ROLE_ADMIN)
def staff_menu_form(request, pk=None):
    item = get_object_or_404(FoodItem, pk=pk) if pk else None
    if request.method == 'POST':
        form = FoodItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, f'Food item {"updated" if item else "added"} successfully.')
            return redirect('canteen:staff_menu_list')
    else:
        form = FoodItemForm(instance=item)
    return render(request, 'canteen/staff_menu_form.html', {'form': form, 'item': item})


@role_required(User.ROLE_STAFF, User.ROLE_ADMIN)
def staff_menu_delete(request, pk):
    item = get_object_or_404(FoodItem, pk=pk)
    if request.method == 'POST':
        item.delete()
        messages.info(request, 'Food item removed.')
    return redirect('canteen:staff_menu_list')


@role_required(User.ROLE_STAFF, User.ROLE_ADMIN)
def staff_menu_toggle_availability(request, pk):
    item = get_object_or_404(FoodItem, pk=pk)
    item.availability = not item.availability
    item.save(update_fields=['availability'])
    return redirect('canteen:staff_menu_list')


@role_required(User.ROLE_STAFF, User.ROLE_ADMIN)
def staff_take_order(request, pk):
    """FR10: canteen staff take (claim) a student/staff order for processing."""
    order = get_object_or_404(Order, pk=pk)
    if order.status != Order.STATUS_PENDING:
        messages.info(request, f'Order #{order.id} has already been taken.')
    else:
        order.status = Order.STATUS_ACCEPTED
        order.taken_by = request.user
        order.save(update_fields=['status', 'taken_by'])
        messages.success(request, f'You have taken Order #{order.id}.')
    return redirect('canteen:order_detail', pk=order.id)


@role_required(User.ROLE_STAFF, User.ROLE_ADMIN)
def staff_orders(request):
    status_filter = request.GET.get('status', '')
    orders = Order.objects.all()
    if status_filter:
        orders = orders.filter(status=status_filter)
    context = {
        'orders': orders,
        'status_filter': status_filter,
        'status_choices': Order.STATUS_CHOICES,
    }
    return render(request, 'canteen/staff_orders.html', context)


# ---------------------------------------------------------------------------
# Administrator: manage users (FR-admin) & reports (FR11)
# ---------------------------------------------------------------------------

@role_required(User.ROLE_ADMIN)
def admin_users(request):
    users = User.objects.exclude(pk=request.user.pk).order_by('role', 'username')
    return render(request, 'canteen/admin_users.html', {'users': users})


@role_required(User.ROLE_ADMIN)
def admin_toggle_user_active(request, pk):
    user = get_object_or_404(User, pk=pk)
    user.is_active = not user.is_active
    user.save(update_fields=['is_active'])
    messages.success(request, f'{user.username} is now {"active" if user.is_active else "deactivated"}.')
    return redirect('canteen:admin_users')


@role_required(User.ROLE_ADMIN)
def admin_change_role(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        new_role = request.POST.get('role')
        if new_role in dict(User.ROLE_CHOICES):
            user.role = new_role
            user.save(update_fields=['role'])
            messages.success(request, f"{user.username}'s role updated to {user.get_role_display()}.")
    return redirect('canteen:admin_users')


@role_required(User.ROLE_ADMIN)
def admin_reports(request):
    completed_orders = Order.objects.exclude(status=Order.STATUS_CANCELLED)

    total_sales = completed_orders.aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
    total_orders = Order.objects.count()

    orders_by_status = Order.objects.values('status').annotate(count=Count('id')).order_by('status')

    popular_items = (
        OrderItem.objects.values('food_name')
        .annotate(total_quantity=Sum('quantity'))
        .order_by('-total_quantity')[:10]
    )

    context = {
        'total_sales': total_sales,
        'total_orders': total_orders,
        'orders_by_status': orders_by_status,
        'popular_items': popular_items,
        'total_users': User.objects.filter(role=User.ROLE_CUSTOMER).count(),
    }
    return render(request, 'canteen/admin_reports.html', context)
