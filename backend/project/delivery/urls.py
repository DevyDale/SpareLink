from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import DeliveryViewSet

router = DefaultRouter()
router.register(r'delivery-personnel', DeliveryViewSet, basename='delivery')

urlpatterns = [
    path('', include(router.urls)),
]