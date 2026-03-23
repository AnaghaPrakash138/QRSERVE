from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    # This links the profile to a specific User
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    # Add any extra fields you want here
    phone_number = models.CharField(max_length=15, blank=True)
    is_customer = models.BooleanField(default=True)

    def __str__(self):
        return self.user.username
class MenuItem(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    diet = models.CharField(max_length=50) # Veg, Non-Veg, Drinks
    category = models.CharField(max_length=50, default="Mains") # Starters, Mains, etc.
    info = models.TextField() # Changed to TextField for longer descriptions
    image_url = models.CharField(max_length=500)
    
    # New fields to match your JavaScript data
    is_popular = models.BooleanField(default=False)
    ingredients = models.TextField(blank=True, help_text="Separate with commas")
    allergens = models.TextField(blank=True, help_text="e.g., Dairy, Nuts")
    average_rating = models.FloatField(default=5.0)

    def __str__(self):
        return self.name

class Order(models.Model):
    STATUS_CHOICES = [('Pending', 'Pending'), ('Preparing', 'Preparing'), ('Served', 'Served')]
    table_number = models.CharField(max_length=10, default="T-04")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

class OrderItem(models.Model):
    # 1. THE MISSING LINK: Connects this item to a specific Order
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    
    # 2. Connects this item to a specific dish from your Menu
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    
    # 3. Customization fields from your JavaScript
    spice_level = models.CharField(max_length=50, default="Medium")
    salt_level = models.CharField(max_length=50, default="Normal")
    special_requests = models.TextField(blank=True, null=True)
    
    # 4. Price field with the default we just added
    final_price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0.00
    )

    def __str__(self):
        return f"{self.menu_item.name} for Table {self.order.table_number}"