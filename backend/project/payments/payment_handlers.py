# payments/payment_handlers.py - Multi-Gateway Payment Handlers
from typing import Dict, Optional
import stripe
from django.conf import settings
import requests
import json


class StripePaymentHandler:
    """Handle Stripe payments"""
    
    def __init__(self):
        stripe.api_key = settings.STRIPE_SECRET_KEY
    
    def create_payment_intent(self, amount: float, currency: str = 'usd', metadata: dict = None) -> Dict:
        """Create Stripe payment intent"""
        try:
            intent = stripe.PaymentIntent.create(
                amount=int(amount * 100),  # Convert to cents
                currency=currency,
                metadata=metadata or {},
                automatic_payment_methods={'enabled': True}
            )
            
            return {
                'success': True,
                'payment_id': intent.id,
                'client_secret': intent.client_secret,
                'status': intent.status
            }
        except stripe.error.StripeError as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def confirm_payment(self, payment_intent_id: str) -> Dict:
        """Confirm Stripe payment"""
        try:
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            return {
                'success': True,
                'status': intent.status,
                'amount': intent.amount / 100
            }
        except stripe.error.StripeError as e:
            return {
                'success': False,
                'error': str(e)
            }


class PayPalPaymentHandler:
    """Handle PayPal payments"""
    
    def __init__(self):
        self.client_id = settings.PAYPAL_CLIENT_ID
        self.client_secret = settings.PAYPAL_CLIENT_SECRET
        self.mode = settings.PAYPAL_MODE
        self.base_url = 'https://api-m.paypal.com' if self.mode == 'live' else 'https://api-m.sandbox.paypal.com'
    
    def get_access_token(self) -> Optional[str]:
        """Get PayPal access token"""
        url = f"{self.base_url}/v1/oauth2/token"
        headers = {
            'Accept': 'application/json',
            'Accept-Language': 'en_US'
        }
        
        try:
            response = requests.post(
                url,
                headers=headers,
                auth=(self.client_id, self.client_secret),
                data={'grant_type': 'client_credentials'}
            )
            
            if response.status_code == 200:
                return response.json().get('access_token')
            return None
        except Exception as e:
            return None
    
    def create_order(self, amount: float, currency: str = 'USD') -> Dict:
        """Create PayPal order"""
        access_token = self.get_access_token()
        if not access_token:
            return {'success': False, 'error': 'Failed to get access token'}
        
        url = f"{self.base_url}/v2/checkout/orders"
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }
        
        payload = {
            'intent': 'CAPTURE',
            'purchase_units': [{
                'amount': {
                    'currency_code': currency,
                    'value': str(amount)
                }
            }]
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload)
            
            if response.status_code == 201:
                data = response.json()
                return {
                    'success': True,
                    'order_id': data['id'],
                    'status': data['status']
                }
            else:
                return {
                    'success': False,
                    'error': response.text
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def capture_order(self, order_id: str) -> Dict:
        """Capture PayPal order"""
        access_token = self.get_access_token()
        if not access_token:
            return {'success': False, 'error': 'Failed to get access token'}
        
        url = f"{self.base_url}/v2/checkout/orders/{order_id}/capture"
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }
        
        try:
            response = requests.post(url, headers=headers)
            
            if response.status_code == 201:
                data = response.json()
                return {
                    'success': True,
                    'order_id': data['id'],
                    'status': data['status']
                }
            else:
                return {
                    'success': False,
                    'error': response.text
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


class FlutterwavePaymentHandler:
    """Handle Flutterwave payments"""
    
    def __init__(self):
        self.public_key = settings.FLUTTERWAVE_PUBLIC_KEY
        self.secret_key = settings.FLUTTERWAVE_SECRET_KEY
        self.base_url = 'https://api.flutterwave.com/v3'
    
    def initialize_payment(self, amount: float, currency: str, customer_email: str, 
                          tx_ref: str, redirect_url: str) -> Dict:
        """Initialize Flutterwave payment"""
        url = f"{self.base_url}/payments"
        headers = {
            'Authorization': f'Bearer {self.secret_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'tx_ref': tx_ref,
            'amount': amount,
            'currency': currency,
            'redirect_url': redirect_url,
            'customer': {
                'email': customer_email
            },
            'customizations': {
                'title': 'CARSPHERE Payment',
                'description': 'Payment for automotive services'
            }
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload)
            
            if response.status_code == 200:
                data = response.json()
                if data['status'] == 'success':
                    return {
                        'success': True,
                        'payment_link': data['data']['link'],
                        'tx_ref': tx_ref
                    }
            
            return {
                'success': False,
                'error': response.text
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def verify_payment(self, transaction_id: str) -> Dict:
        """Verify Flutterwave payment"""
        url = f"{self.base_url}/transactions/{transaction_id}/verify"
        headers = {
            'Authorization': f'Bearer {self.secret_key}'
        }
        
        try:
            response = requests.get(url, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if data['status'] == 'success':
                    return {
                        'success': True,
                        'status': data['data']['status'],
                        'amount': data['data']['amount'],
                        'currency': data['data']['currency']
                    }
            
            return {
                'success': False,
                'error': response.text
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


# Factory to get payment handler
def get_payment_handler(gateway: str):
    """Get payment handler based on gateway"""
    handlers = {
        'stripe': StripePaymentHandler,
        'paypal': PayPalPaymentHandler,
        'flutterwave': FlutterwavePaymentHandler
    }
    
    handler_class = handlers.get(gateway.lower())
    if handler_class:
        return handler_class()
    raise ValueError(f"Unsupported payment gateway: {gateway}")
