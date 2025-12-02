from celery import shared_task
from django.core.cache import cache
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


@shared_task
def update_order_status_task(order_id, new_status):
    """Background task to handle order status updates"""
    try:
        from .models import Order
        
        order = Order.objects.get(id=order_id)
        
        # Log the status change
        logger.info(f"Order #{order_id} status changed to {new_status}")
        
        # Update delivery time if delivered
        if new_status == 'delivered' and not order.actual_delivery_time:
            order.actual_delivery_time = timezone.now()
            order.save()
        
        # Clear relevant caches
        cache.delete(f"orders_{order.customer.id}_*")
        
        # Here you could add:
        # - Send email/SMS notifications
        # - Update analytics
        # - Trigger webhooks
        # - Send push notifications
        
        return f"Order #{order_id} status updated successfully"
    
    except Exception as e:
        logger.error(f"Error updating order #{order_id}: {str(e)}")
        return f"Error: {str(e)}"


@shared_task
def cleanup_old_orders():
    """Periodic task to archive old delivered orders"""
    from .models import Order
    from datetime import timedelta
    
    cutoff_date = timezone.now() - timedelta(days=90)
    old_orders = Order.objects.filter(
        status='delivered',
        actual_delivery_time__lt=cutoff_date
    )
    
    count = old_orders.count()
    # Here you could archive to a different table or storage
    
    logger.info(f"Found {count} old orders for cleanup")
    return f"Processed {count} old orders"
