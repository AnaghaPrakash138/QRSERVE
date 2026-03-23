from django.urls import path
from . import views

urlpatterns = [
    # --- PAGE ROUTES ---
    # Root shows login
    path('', views.CustomLoginView.as_view(), name='login'),
    # Menu page (the main ordering app)
    path('menu/', views.home, name='home'),
    
    # --- API ROUTES (For JavaScript to talk to Django) ---
    # Fetch menu data
    path('api/menu/', views.get_menu, name='menu_api'),
    
    # Place a new order
    path('api/order/', views.place_order, name='place_order_api'),
    
    # Update order status (The new one for your Staff Dashboard!)
    # <int:order_id> tells Django to expect a number in the URL
    path('api/order/<int:order_id>/update/', views.update_order_status, name='update_status_api'),
    path('api/active-orders/', views.get_active_orders, name='active_orders_api'),
    path('staff-kitchen/', views.staff_dashboard, name='staff_dashboard'),
    path('', views.CustomLoginView.as_view(), name='login'),
    path('signup/', views.CustomSignupView.as_view(), name='signup'),
]