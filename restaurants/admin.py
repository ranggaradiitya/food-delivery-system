from django.contrib import admin
from .models import Restaurant, Category, MenuItem


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    """Admin for Restaurant model"""
    list_display = ('name', 'owner', 'rating', 'is_active', 'created_at')
    list_filter = ('is_active', 'rating', 'created_at')
    search_fields = ('name', 'description', 'address')
    ordering = ('-rating', 'name')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin for Category model"""
    list_display = ('name', 'description')
    search_fields = ('name',)
    ordering = ('name',)


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    """Admin for MenuItem model"""
    list_display = ('name', 'restaurant', 'category', 'price', 'is_available', 'created_at')
    list_filter = ('is_available', 'is_vegetarian', 'is_vegan', 'category')
    search_fields = ('name', 'description')
    ordering = ('restaurant', 'name')
    readonly_fields = ('created_at', 'updated_at')
