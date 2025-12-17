# merchant/views.py
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import MerchantHub
from .serializers import MerchantHubSerializer

class MerchantHubViewSet(viewsets.ModelViewSet):
    queryset = MerchantHub.objects.all()
    serializer_class = MerchantHubSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Only show merchant's own company
        return MerchantHub.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=False, methods=['get'])
    def my_hub(self, request):
        hub = get_object_or_404(MerchantHub, owner=request.user)
        serializer = self.get_serializer(hub)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def dashboard(self, request, pk=None):
        hub = self.get_object()
        from order.models import Order
        from django.utils import timezone
        today = timezone.now().date()

        data = {
            "company_name": hub.company_name,
            "total_revenue": sum(o.total_price for o in hub.orders.filter(status='completed')),
            "today_revenue": sum(o.total_price for o in hub.orders.filter(status='completed', created_at__date=today)),
            "active_orders": hub.orders.filter(status__in=['pending', 'assigned_mechanic', 'in_transit']).count(),
            "total_orders": hub.orders.count(),
            "total_mechanics": hub.mechanics.count(),
            "online_mechanics": hub.mechanics.filter(status='on_duty').count(),
            "total_delivery": hub.delivery_team.count(),
            "active_deliveries": hub.delivery_team.filter(current_location__isnull=False).count(),
            "flagged_employees": hub.mechanics.filter(avg_rating__lt=3.0).count() + hub.delivery_team.filter(avg_rating__lt=3.0).count(),
        }
        return Response(data)