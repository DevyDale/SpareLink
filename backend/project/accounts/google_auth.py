# accounts/google_auth.py - Google OAuth Implementation for CARSPHERE
from google.oauth2 import id_token
from google.auth.transport import requests
from django.conf import settings
from rest_framework.exceptions import AuthenticationFailed
from .models import User
import secrets


class GoogleAuthHandler:
    """Handle Google OAuth authentication for CARSPHERE"""
    
    @staticmethod
    def verify_google_token(token: str) -> dict:
        """
        Verify Google ID token and return user info
        """
        try:
            # Verify the token with Google
            idinfo = id_token.verify_oauth2_token(
                token,
                requests.Request(),
                settings.GOOGLE_OAUTH_CLIENT_ID
            )
            
            # Verify the token is for our app
            if idinfo['iss'] not in ['accounts.google.com', 'https://accounts.google.com']:
                raise AuthenticationFailed('Invalid token issuer')
            
            return {
                'google_id': idinfo['sub'],
                'email': idinfo['email'],
                'first_name': idinfo.get('given_name', ''),
                'last_name': idinfo.get('family_name', ''),
                'profile_picture': idinfo.get('picture', ''),
                'email_verified': idinfo.get('email_verified', False)
            }
        except ValueError as e:
            raise AuthenticationFailed(f'Invalid Google token: {str(e)}')
    
    @staticmethod
    def get_or_create_user(google_user_info: dict, role: str = 'customer') -> User:
        """
        Get existing user or create new user from Google account
        """
        google_id = google_user_info['google_id']
        email = google_user_info['email']
        
        # Try to find user by Google ID
        user = User.objects.filter(google_id=google_id).first()
        
        if not user:
            # Try to find user by email
            user = User.objects.filter(email=email).first()
            
            if user:
                # Link Google account to existing user
                user.google_id = google_id
                user.auth_provider = 'google'
                if not user.profile_picture and google_user_info.get('profile_picture'):
                    user.profile_picture = google_user_info['profile_picture']
                user.save()
            else:
                # Create new user
                username = email.split('@')[0] + '_' + secrets.token_hex(4)
                
                user = User.objects.create(
                    username=username,
                    email=email,
                    google_id=google_id,
                    first_name=google_user_info.get('first_name', ''),
                    last_name=google_user_info.get('last_name', ''),
                    profile_picture=google_user_info.get('profile_picture', ''),
                    auth_provider='google',
                    role=role,
                    is_verified=google_user_info.get('email_verified', False),
                    is_active=True
                )
                # No password needed for Google auth users
        
        return user
