from django.shortcuts import render
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.core.cache import cache
from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderCreateSerializer, OrderItemSerializer
from .tasks import update_order_status_task

class OrderViewSet(viewsets.ModelViewSet):
    """ViewSet for order CRUD operations"""
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'restaurant', 'delivery_driver']
    ordering_fields = ['created_at', 'total']
    
    def get_queryset(self):
        user = self.request.user
        
        # Customers see their own orders
        if user.user_type == 'customer':
            return Order.objects.filter(customer=user)
        
        # Restaurant owners see orders for their restaurants
        elif user.user_type == 'restaurant_owner':
            return Order.objects.filter(restaurant__owner=user)
        
        # Delivery drivers see their assigned orders
        elif user.user_type == 'delivery_driver':
            return Order.objects.filter(delivery_driver=user)
        
        # Superusers see all orders
        return Order.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        return OrderSerializer
    
    def list(self, request, *args, **kwargs):
        # Try to get from cache
        cache_key = f"orders_{request.user.id}_{request.GET.urlencode()}"
        cached_data = cache.get(cache_key)
        
        if cached_data:
            return Response(cached_data)
        
        response = super().list(request, *args, **kwargs)
        
        # Cache for 1 minute (orders change frequently)
        cache.set(cache_key, response.data, 60)
        
        return response
    
    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """Update order status"""
        order = self.get_object()
        new_status = request.data.get('status')
        
        if new_status not in dict(Order.STATUS_CHOICES):
            return Response(
                {'error': 'Invalid status'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        order.status = new_status
        order.save()
        
        # Trigger async task to send notifications
        update_order_status_task.delay(order.id, new_status)
        
        # Clear cache
        cache.delete(f"orders_{order.customer.id}_*")
        
        serializer = self.get_serializer(order)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def track(self, request, pk=None):
        """Track order status"""
        order = self.get_object()
        return Response({
            'order_id': order.id,
            'status': order.status,
            'estimated_delivery_time': order.estimated_delivery_time,
            'actual_delivery_time': order.actual_delivery_time,
            'restaurant': order.restaurant.name,
            'delivery_address': order.delivery_address,
        })
