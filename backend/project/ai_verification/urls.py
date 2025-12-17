# ai_verification/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import VerificationViewSet, ReputationViewSet, AIFlagViewSet

router = DefaultRouter()
router.register(r'verifications', VerificationViewSet, basename='verification')
router.register(r'reputation', ReputationViewSet, basename='reputation')
router.register(r'flags', AIFlagViewSet, basename='aiflag')

urlpatterns = [
    path('', include(router.urls)),
]
