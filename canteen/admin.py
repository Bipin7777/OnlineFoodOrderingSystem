from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Cart, CartItem, FoodItem, Order, OrderItem, Payment, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Canteen System Info', {'fields': ('role', 'college_id')}),
    )
    list_display = ['username', 'email', 'role', 'college_id', 'is_active']
    list_filter = ['role', 'is_active']


@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'availability']
    list_filter = ['category', 'availability']
    search_fields = ['name']


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'status', 'taken_by', 'total_amount', 'order_date']
    list_filter = ['status']
    inlines = [OrderItemInline]


admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(Payment)
