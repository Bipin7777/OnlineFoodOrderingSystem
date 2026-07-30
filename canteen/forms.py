from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import FoodItem, Order, Payment, User


class BootstrapFormMixin:
    """Adds Bootstrap's `form-control` / `form-check-input` classes to every field."""

    def _style_fields(self):
        for name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault('class', 'form-check-input')
            elif isinstance(widget, forms.RadioSelect):
                widget.attrs.setdefault('class', 'form-check-input')
            elif isinstance(widget, forms.Select):
                widget.attrs.setdefault('class', 'form-select')
            else:
                widget.attrs.setdefault('class', 'form-control')


class RegisterForm(BootstrapFormMixin, UserCreationForm):
    """FR1: Students and staff register using their college ID."""
    email = forms.EmailField(required=True)
    college_id = forms.CharField(required=True, label='College / Staff ID')
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=False)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'college_id', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.college_id = self.cleaned_data['college_id']
        user.role = User.ROLE_CUSTOMER
        if commit:
            user.save()
        return user


class FoodItemForm(BootstrapFormMixin, forms.ModelForm):
    """FR9: canteen staff add / edit / remove food items."""
    class Meta:
        model = FoodItem
        fields = ['name', 'description', 'price', 'category', 'availability', 'image']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()


class CheckoutForm(BootstrapFormMixin, forms.Form):
    """FR6: choose digital payment or cash on pickup."""
    method = forms.ChoiceField(choices=Payment.METHOD_CHOICES, widget=forms.RadioSelect)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()


class OrderStatusForm(BootstrapFormMixin, forms.ModelForm):
    """FR10: canteen staff update order status."""

    class Meta:
        model = Order
        fields = ['status']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()


class StyledLoginForm(BootstrapFormMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()


class CanteenStaffLoginForm(BootstrapFormMixin, AuthenticationForm):
    """Separate login form for the Canteen Management portal.

    Behaves like the normal login form but rejects customer accounts,
    so students only ever use the regular login page while canteen
    staff (and admins, who can do everything staff can) sign in here
    to view and take student/staff orders.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if user.role not in (User.ROLE_STAFF, User.ROLE_ADMIN):
            raise forms.ValidationError(
                'This login is reserved for canteen management staff. '
                'Students and staff customers should use the regular login page.',
                code='not_canteen_staff',
            )


class AdminLoginForm(BootstrapFormMixin, AuthenticationForm):
    """Separate login form for the Administrator portal.

    Behaves like the normal login form but additionally rejects any
    account that isn't an Administrator, so students/staff can't use
    this entry point.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if user.role != User.ROLE_ADMIN:
            raise forms.ValidationError(
                'This login is reserved for administrators. '
                'Students and staff should use the regular login page.',
                code='not_admin',
            )
