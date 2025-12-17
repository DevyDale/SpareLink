from rest_framework import viewsets, permissions
from .models import DeliveryProfile
from .serializers import DeliverySerializer, DeliveryCreateSerializer

class DeliveryViewSet(viewsets.ModelViewSet):
    queryset = DeliveryProfile.objects.all()
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return DeliveryCreateSerializer
        return DeliverySerializer