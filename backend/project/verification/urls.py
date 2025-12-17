from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import VerificationDocumentViewSet, AICaseFlagViewSet, VerificationDocumentUploadView

router = DefaultRouter()
router.register(r'documents', VerificationDocumentViewSet, basename="verificationdoc")
router.register(r'flags', AICaseFlagViewSet, basename="aiflag")

urlpatterns = [
    # ✅ Upload path first to prevent router from capturing it
    path("documents/upload/", VerificationDocumentUploadView.as_view(), name="verification-document-upload"),

    # Then include the router
    path("", include(router.urls)),
]