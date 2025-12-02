from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    """Inline admin for order items"""
    model = OrderItem
    extra = 0
    readonly_fields = ('price', 'menu_item')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin for Order model"""
    list_display = ('id', 'customer', 'restaurant', 'status', 'total', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('customer__username', 'restaurant__name')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at', 'subtotal', 'total')
    inlines = [OrderItemInline]
    
    fieldsets = (
        ('Order Info', {
            'fields': ('customer', 'restaurant', 'delivery_driver', 'status')
        }),
        ('Delivery', {
            'fields': ('delivery_address', 'delivery_instructions', 'estimated_delivery_time', 'actual_delivery_time')
        }),
        ('Pricing', {
            'fields': ('subtotal', 'delivery_fee', 'tax', 'total')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Admin for OrderItem model"""
    list_display = ('order', 'menu_item', 'quantity', 'price', 'get_subtotal')
    search_fields = ('order__id', 'menu_item__name')
    ordering = ('-order__created_at',)
