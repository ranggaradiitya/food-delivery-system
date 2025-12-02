from django.shortcuts import render
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.core.cache import cache
from .models import Task
from .serializers import TaskSerializer


class TaskViewSet(viewsets.ModelViewSet):
    """ViewSet for task CRUD operations"""
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'category']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'updated_at']
    
    def get_queryset(self):
        # Users only see their own tasks
        return Task.objects.filter(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def mark_delivered(self, request, pk=None):
        """Mark task as delivered"""
        task = self.get_object()
        task.status = 'delivered'
        task.save()
        
        # Clear cache
        cache.delete(f"tasks_{request.user.id}_*")
        
        serializer = self.get_serializer(task)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_pending(self, request, pk=None):
        """Mark task as pending"""
        task = self.get_object()
        task.status = 'pending'
        task.save()
        
        # Clear cache
        cache.delete(f"tasks_{request.user.id}_*")
        
        serializer = self.get_serializer(task)
        return Response(serializer.data)
