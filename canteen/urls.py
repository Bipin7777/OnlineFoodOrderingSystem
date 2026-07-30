from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = 'canteen'

urlpatterns = [
    path('', views.home, name='home'),

    # Auth
    path('register/', views.register, name='register'),
    path('login/', views.CanteenLoginView.as_view(), name='login'),
    path('staff-login/', views.CanteenStaffLoginView.as_view(), name='staff_login'),
    path('admin-login/', views.AdminLoginView.as_view(), name='admin_login'),
    path('logout/', views.logout_view, name='logout'),

    # Menu
    path('menu/', views.menu_list, name='menu_list'),
    path('menu/<int:pk>/', views.food_detail, name='food_detail'),

    # Cart
    path('cart/', views.cart_view, name='cart_view'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:pk>/', views.update_cart_item, name='update_cart_item'),
    path('cart/remove/<int:pk>/', views.remove_from_cart, name='remove_from_cart'),

    # Checkout / Orders
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.order_history, name='order_history'),
    path('orders/<int:pk>/', views.order_detail, name='order_detail'),

    # Staff
    path('staff/', views.staff_dashboard, name='staff_dashboard'),
    path('staff/menu/', views.staff_menu_list, name='staff_menu_list'),
    path('staff/menu/add/', views.staff_menu_form, name='staff_menu_add'),
    path('staff/menu/<int:pk>/edit/', views.staff_menu_form, name='staff_menu_edit'),
    path('staff/menu/<int:pk>/delete/', views.staff_menu_delete, name='staff_menu_delete'),
    path('staff/menu/<int:pk>/toggle/', views.staff_menu_toggle_availability, name='staff_menu_toggle'),
    path('staff/orders/', views.staff_orders, name='staff_orders'),
    path('staff/orders/<int:pk>/take/', views.staff_take_order, name='staff_take_order'),

    # Admin
    path('admin-panel/users/', views.admin_users, name='admin_users'),
    path('admin-panel/users/<int:pk>/toggle/', views.admin_toggle_user_active, name='admin_toggle_user_active'),
    path('admin-panel/users/<int:pk>/role/', views.admin_change_role, name='admin_change_role'),
    path('admin-panel/reports/', views.admin_reports, name='admin_reports'),
]
