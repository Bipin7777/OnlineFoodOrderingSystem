from .models import Cart


def cart_item_count(request):
    count = 0
    if request.user.is_authenticated and getattr(request.user, 'role', None) == 'customer':
        cart = Cart.objects.filter(user=request.user).first()
        if cart:
            count = cart.total_items
    return {'cart_item_count': count}
