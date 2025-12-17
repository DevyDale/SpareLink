from rest_framework import viewsets, permissions
from .models import Notification
from .serializers import NotificationSerializer, NotificationCreateSerializer

class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all().order_by('-created_at')
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return NotificationCreateSerializer
        return NotificationSerializer