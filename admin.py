from django.contrib import admin
from .models import MenuItem, Order, OrderItem

# This allows you to see the items inside the order page
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'table_number', 'status', 'created_at')
    list_filter = ('status', 'table_number')
    inlines = [OrderItemInline]

admin.site.register(MenuItem)
admin.site.register(Order, OrderAdmin)