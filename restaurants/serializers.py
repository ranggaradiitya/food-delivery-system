from rest_framework import serializers
from .models import Restaurant, Category, MenuItem


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for food categories"""
    class Meta:
        model = Category
        fields = ('id', 'name', 'description')


class MenuItemSerializer(serializers.ModelSerializer):
    """Serializer for menu items"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    restaurant_name = serializers.CharField(source='restaurant.name', read_only=True)
    
    class Meta:
        model = MenuItem
        fields = ('id', 'restaurant', 'restaurant_name', 'category', 'category_name',
                  'name', 'description', 'price', 'image', 'is_available', 
                  'is_vegetarian', 'is_vegan', 'preparation_time', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class RestaurantSerializer(serializers.ModelSerializer):
    """Serializer for restaurants"""
    owner_name = serializers.CharField(source='owner.username', read_only=True)
    menu_items_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Restaurant
        fields = ('id', 'owner', 'owner_name', 'name', 'description', 'address', 
                  'phone_number', 'email', 'image', 'rating', 'is_active', 
                  'opening_time', 'closing_time', 'delivery_fee', 'menu_items_count',
                  'created_at', 'updated_at')
        read_only_fields = ('id', 'rating', 'created_at', 'updated_at')
    
    def get_menu_items_count(self, obj):
        return obj.menu_items.filter(is_available=True).count()


class RestaurantDetailSerializer(RestaurantSerializer):
    """Detailed serializer for restaurants with menu items"""
    menu_items = MenuItemSerializer(many=True, read_only=True)
    
    class Meta(RestaurantSerializer.Meta):
        fields = RestaurantSerializer.Meta.fields + ('menu_items',)
