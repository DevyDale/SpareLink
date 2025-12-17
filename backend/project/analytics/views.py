from rest_framework import viewsets, permissions
from .models import MerchantAnalytics, MechanicAnalytics, DeliveryAnalytics
from .serializers import MerchantAnalyticsSerializer, MechanicAnalyticsSerializer, DeliveryAnalyticsSerializer

class MerchantAnalyticsViewSet(viewsets.ModelViewSet):
    queryset = MerchantAnalytics.objects.all()
    serializer_class = MerchantAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]

class MechanicAnalyticsViewSet(viewsets.ModelViewSet):
    queryset = MechanicAnalytics.objects.all()
    serializer_class = MechanicAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]

class DeliveryAnalyticsViewSet(viewsets.ModelViewSet):
    queryset = DeliveryAnalytics.objects.all()
    serializer_class = DeliveryAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]