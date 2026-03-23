from django.shortcuts import render,redirect 
from .models import MenuItem
from django.contrib.auth.models import User
from django.views import View
from django.contrib.auth import login
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.views import LoginView
from django.contrib.auth.decorators import login_required
from .models import UserProfile
from django.db import transaction


import json

def home(request):
    items = MenuItem.objects.all()
    return render(request, 'orders/index.html', {'items': items})

def get_menu(request):
    items = list(MenuItem.objects.all().values(
        'id', 'name', 'price', 'diet', 'category', 'info', 
        'image_url', 'is_popular', 'ingredients', 'allergens', 'average_rating'
    ))
    return JsonResponse(items, safe=False)
# orders/views.py


class CustomLoginView(LoginView):
    template_name = 'orders/login.html' # Use your existing file!

    def get_success_url(self):
        # orders/
        user = self.request.user
        if user.is_staff or user.is_superuser:
            return '/staff-kitchen/'  # Direct link to your dashboard
        return '/menu/'
    
import json
from django.views.decorators.csrf import csrf_exempt
from .models import Order, OrderItem, MenuItem

@csrf_exempt
def place_order(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            # 1. Create the Main Order
            # JavaScript sends 'table_number' and 'items'
            new_order = Order.objects.create(
                table_number=data.get('table_number', 'T-04'),
                status='Pending'
            )

            # 2. Loop through the items
            for item in data.get('items', []):
                menu_item = MenuItem.objects.get(id=item['menu_item_id'])
                
                # IMPORTANT: Get the 'customs' object from JS
                customs = item.get('customs', {})
                
                OrderItem.objects.create(
                    order=new_order,
                    menu_item=menu_item,
                    # We map the JS keys ('spicy', 'salt', 'specialRequest') 
                    # to your Django Model fields:
                    spice_level=customs.get('spicy', 'Medium'),
                    salt_level=customs.get('salt', 'Normal'),
                    special_requests=customs.get('specialRequest', '')
                )

            return JsonResponse({'status': 'success', 'order_id': new_order.id})
        except Exception as e:
            print(f"Error saving order: {e}")
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
        

@csrf_exempt
@require_POST
def update_order_status(request, order_id):
    try:
        data = json.loads(request.body)
        new_status = data.get('status')
        
        # 1. Find the order in the database
        order = Order.objects.get(id=order_id)
        
        # 2. Update and save
        order.status = new_status
        order.save()
        
        return JsonResponse({'status': 'success', 'new_status': order.status})
    except Order.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Order not found'}, status=404)
    except Exception as e:
        return Json_Response({'status': 'error', 'message': str(e)}, status=500)
    
def get_active_orders(request):
    # Fetch orders that are not 'Served'
    active_orders = Order.objects.filter(status__in=['Pending', 'Preparing']).order_by('-created_at')
    
    data = []
    for order in active_orders:
        items = []
        for oi in order.items.all():
            items.append({
                'id': oi.id,
                'menu_item_name': oi.menu_item.name,
                'spice_level': oi.spice_level,
                'salt_level': oi.salt_level,
                'special_requests': oi.special_requests,
                'category': oi.menu_item.category
            })
        
        data.append({
            'id': order.id,
            'table_number': order.table_number,
            'status': order.status,
            'time': order.created_at.strftime("%I:%M %p"),
            'items': items
        })
    
    return JsonResponse(data, safe=False)

class StaffLoginView(LoginView):
    template_name = 'orders/login.html'
    # This tells Django where to go after the chef logs in
    next_page = 'staff_dashboard'

@login_required(login_url='/login/') # Redirects to login if not authenticated
def staff_dashboard(request):
    return render(request, 'orders/staff.html')


def signup_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        if User.objects.filter(username=username).exists():
            return JsonResponse({'error': 'Username already exists'}, status=400)
            
        # This creates a real user in your MacBook's database
        user=User.objects.create_user(username=username, password=password)
        return JsonResponse({'success': 'User created!'})
    return JsonResponse({'error': 'Invalid request'}, status=400)


class CustomSignupView(View):
    def post(self, request):
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')

        if User.objects.filter(username=username).exists():
            return JsonResponse({'error': 'Username already exists'}, status=400)

        # Create the user
        user = User.objects.create_user(username=username, password=password)
        
        # Log them in automatically so they don't have to sign in again!
        login(request, user)
        
        return JsonResponse({'url': '/menu/'})