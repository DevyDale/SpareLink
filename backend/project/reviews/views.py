from rest_framework import viewsets, permissions
from .models import MechanicReview, DeliveryReview
from .serializers import (
    MechanicReviewSerializer,
    MechanicReviewCreateSerializer,
    DeliveryReviewSerializer,
    DeliveryReviewCreateSerializer
)

# ======================================
# 1. Mechanic Review ViewSet
# ======================================
class MechanicReviewViewSet(viewsets.ModelViewSet):
    queryset = MechanicReview.objects.select_related('mechanic', 'customer', 'booking').all().order_by('-created_at')
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return MechanicReviewCreateSerializer
        return MechanicReviewSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'customer':
            # Customers see their own reviews
            return self.queryset.filter(customer=user)
        elif user.role == 'mechanic':
            # Mechanics see reviews about them
            return self.queryset.filter(mechanic__user=user)
        # Others see nothing
        return self.queryset.none()


# ======================================
# 2. Delivery Review ViewSet
# ======================================
class DeliveryReviewViewSet(viewsets.ModelViewSet):
    queryset = DeliveryReview.objects.select_related('delivery_person', 'customer', 'order').all().order_by('-created_at')
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return DeliveryReviewCreateSerializer
        return DeliveryReviewSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'customer':
            # Customers see their own delivery reviews
            return self.queryset.filter(customer=user)
        elif user.role == 'delivery_person':
            # Delivery persons see reviews about them
            return self.queryset.filter(delivery_person__user=user)
        return self.queryset.none()