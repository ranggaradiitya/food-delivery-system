from rest_framework import serializers
from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    """Serializer for task CRUD operations"""
    user_name = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Task
        fields = ('id', 'user', 'user_name', 'title', 'description', 'category', 
                  'status', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'created_at', 'updated_at')
    
    def create(self, validated_data):
        # Automatically assign the current user
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)
