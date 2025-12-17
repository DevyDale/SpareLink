# merchant/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MerchantHubViewSet

router = DefaultRouter()
router.register(r'hub', MerchantHubViewSet, basename='merchanthub')

urlpatterns = [
    path('', include(router.urls)),
]