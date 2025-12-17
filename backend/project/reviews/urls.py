from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import MechanicReviewViewSet, DeliveryReviewViewSet

router = DefaultRouter()
router.register(r'mechanic-reviews', MechanicReviewViewSet, basename='mechanicreview')
router.register(r'delivery-reviews', DeliveryReviewViewSet, basename='deliveryreview')

urlpatterns = [
    path('', include(router.urls)),
]