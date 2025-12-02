from rest_framework import serializers
from .models import Order, OrderItem
from restaurants.serializers import MenuItemSerializer
import decimal


class OrderItemSerializer(serializers.ModelSerializer):
    """Serializer for order items"""
    menu_item_name = serializers.CharField(source='menu_item.name', read_only=True)
    menu_item_details = MenuItemSerializer(source='menu_item', read_only=True)
    subtotal = serializers.SerializerMethodField()
    
    class Meta:
        model = OrderItem
        fields = ('id', 'order', 'menu_item', 'menu_item_name', 'menu_item_details',
                  'quantity', 'price', 'special_instructions', 'subtotal')
        read_only_fields = ('id',)
    
    def get_subtotal(self, obj):
        return obj.get_subtotal()


class OrderSerializer(serializers.ModelSerializer):
    """Serializer for orders"""
    customer_name = serializers.CharField(source='customer.username', read_only=True)
    restaurant_name = serializers.CharField(source='restaurant.name', read_only=True)
    driver_name = serializers.CharField(source='delivery_driver.username', read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = Order
        fields = ('id', 'customer', 'customer_name', 'restaurant', 'restaurant_name',
                  'delivery_driver', 'driver_name', 'status', 'delivery_address',
                  'delivery_instructions', 'subtotal', 'delivery_fee', 'tax', 'total',
                  'estimated_delivery_time', 'actual_delivery_time', 'items',
                  'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class OrderCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating orders"""
    items = serializers.ListField(write_only=True)
    
    class Meta:
        model = Order
        fields = ('restaurant', 'delivery_address', 'delivery_instructions', 
                  'items', 'delivery_fee', 'tax')
    
    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError("Order must contain at least one item.")
        return value
    
    def create(self, validated_data):
        items_data = validated_data.pop('items')
        customer = self.context['request'].user
        
        # Calculate subtotal
        from restaurants.models import MenuItem
        subtotal = 0
        for item_data in items_data:
            menu_item = MenuItem.objects.get(id=item_data['menu_item_id'])
            subtotal += menu_item.price * item_data['quantity']
        
        # Get delivery fee from restaurant or use provided
        restaurant = validated_data['restaurant']
        if 'delivery_fee' not in validated_data:
            validated_data['delivery_fee'] = restaurant.delivery_fee
        
        # Calculate tax (assuming 10%)
        if 'tax' not in validated_data:
            validated_data['tax'] = decimal.Decimal(subtotal) * decimal.Decimal('0.10')
        
        # Create order
        order = Order.objects.create(
            customer=customer,
            subtotal=subtotal,
            total=subtotal + validated_data['delivery_fee'] + validated_data['tax'],
            **validated_data
        )
        
        # Create order items
        for item_data in items_data:
            menu_item = MenuItem.objects.get(id=item_data['menu_item_id'])
            OrderItem.objects.create(
                order=order,
                menu_item=menu_item,
                quantity=item_data['quantity'],
                price=menu_item.price,
                special_instructions=item_data.get('special_instructions', '')
            )
        
        return order
