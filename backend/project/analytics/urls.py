from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import MerchantAnalyticsViewSet, MechanicAnalyticsViewSet, DeliveryAnalyticsViewSet

router = DefaultRouter()
router.register(r'merchant-analytics', MerchantAnalyticsViewSet, basename='merchantanalytics')
router.register(r'mechanic-analytics', MechanicAnalyticsViewSet, basename='mechanicanalytics')
router.register(r'delivery-analytics', DeliveryAnalyticsViewSet, basename='deliveryanalytics')

urlpatterns = [
    path('', include(router.urls)),
]