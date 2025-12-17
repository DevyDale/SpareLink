# accounts/views.py
from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings
import requests
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

from .models import User
from .serializers import RegisterSerializer, UserSerializer, GoogleAuthSerializer
from .google_auth import GoogleAuthHandler
from verification.tasks import process_verification_document  # updated task import


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer


class SavePushTokenView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        token = request.data.get('expo_push_token')
        if token:
            request.user.expo_push_token = token
            request.user.save(update_fields=['expo_push_token'])
            return Response({"success": True})
        return Response({"error": "No token provided"}, status=400)


class UserDetailView(generics.RetrieveAPIView):
    queryset = User.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user  # Always return current user


class GoogleLoginView(generics.GenericAPIView):
    """Google OAuth 2.0 Login/Signup for CARSPHERE"""
    serializer_class = GoogleAuthSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        google_token = serializer.validated_data['token']
        role = serializer.validated_data.get('role', 'customer')

        try:
            # Verify Google token and get user info
            google_user_info = GoogleAuthHandler.verify_google_token(google_token)
            
            # Get or create user
            user = GoogleAuthHandler.get_or_create_user(google_user_info, role=role)
            
            # Trigger AI verification for mechanics and delivery personnel
            if user.role in ['mechanic', 'delivery_rider'] and google_user_info.get('profile_picture'):
                process_verification_document.delay(user.id, google_user_info['profile_picture'])

            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data,
                'message': 'Login successful'
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                "error": str(e)
            }, status=status.HTTP_400_BAD_REQUEST)