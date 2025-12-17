# ai_verification/tasks.py - Celery tasks for AI processing
from celery import shared_task
from django.utils import timezone
from django.contrib.auth import get_user_model
import pytesseract
from PIL import Image
import requests
import io

from .models import VerificationRecord, ReputationScore, AIFlag
from .groq_client import groq_client

User = get_user_model()


@shared_task
def process_document_verification(verification_id: int):
    """
    Process document verification with OCR and AI analysis
    """
    try:
        verification = VerificationRecord.objects.get(id=verification_id)
        verification.status = 'processing'
        verification.save()
        
        # Download document image
        response = requests.get(verification.document_url, timeout=30)
        image = Image.open(io.BytesIO(response.content))
        
        # Extract text using OCR
        extracted_text = pytesseract.image_to_string(image)
        
        # Analyze with Groq AI
        ai_result = groq_client.verify_document(
            extracted_text,
            verification.document_type or "ID"
        )
        
        # Update verification record
        verification.ai_confidence_score = ai_result.get('confidence_score', 0)
        verification.extracted_data = ai_result.get('extracted_data', {})
        verification.fraud_indicators = ai_result.get('fraud_indicators', [])
        verification.is_fraudulent = not ai_result.get('is_valid', False)
        
        # Auto-approve if high confidence and no fraud
        if ai_result.get('confidence_score', 0) >= 85 and ai_result.get('is_valid', False):
            verification.approve()
        elif ai_result.get('recommendation') == 'REJECT':
            verification.reject(reason="Failed AI verification")
        else:
            verification.status = 'flagged'
            verification.save()
        
        return {
            'status': 'success',
            'verification_id': verification_id,
            'result': ai_result.get('recommendation')
        }
        
    except Exception as e:
        return {
            'status': 'error',
            'verification_id': verification_id,
            'error': str(e)
        }


@shared_task
def monitor_user_reputation(user_id: int):
    """
    Monitor user reputation and flag if needed
    """
    try:
        user = User.objects.get(id=user_id)
        reputation, created = ReputationScore.objects.get_or_create(user=user)
        
        # Gather performance data
        from reviews.models import Review
        from order.models import Order
        
        reviews = Review.objects.filter(reviewed_user=user)
        orders = Order.objects.filter(assigned_mechanic=user) | Order.objects.filter(delivery_person=user)
        
        user_data = {
            'total_jobs': orders.count(),
            'completed_jobs': orders.filter(status='completed').count(),
            'cancelled_jobs': orders.filter(status='cancelled').count(),
            'average_rating': reviews.aggregate(avg=models.Avg('rating'))['avg'] or 0,
            'recent_ratings': list(reviews.order_by('-created_at')[:10].values_list('rating', flat=True)),
            'complaints': reviews.filter(rating__lte=2).count(),
            'late_deliveries': orders.filter(status='completed', is_late=True).count() if hasattr(orders.first(), 'is_late') else 0
        }
        
        # Analyze with AI
        ai_analysis = groq_client.analyze_reputation(user_data)
        
        # Update reputation score
        reputation.score = ai_analysis.get('reputation_score', reputation.score)
        reputation.average_rating = user_data['average_rating']
        reputation.total_jobs = user_data['total_jobs']
        reputation.completed_jobs = user_data['completed_jobs']
        reputation.cancelled_jobs = user_data['cancelled_jobs']
        reputation.save()
        
        # Take action based on AI recommendation
        action = ai_analysis.get('recommended_action', 'NONE')
        
        if action == 'WARNING':
            reputation.flag_user(
                reason=f"AI Warning: {ai_analysis.get('reasoning', 'Performance concerns')}"
            )
            
            # Create AI Flag
            AIFlag.objects.create(
                user=user,
                flag_type='low_rating',
                severity='medium',
                description=ai_analysis.get('reasoning', 'Low performance detected'),
                ai_reasoning=ai_analysis
            )
            
        elif action == 'SUSPEND':
            reputation.auto_suspend(
                reason=f"Auto-suspended: {ai_analysis.get('reasoning', 'Poor performance')}"
            )
            
            AIFlag.objects.create(
                user=user,
                flag_type='low_rating',
                severity='high',
                description='Auto-suspended due to poor performance',
                ai_reasoning=ai_analysis,
                action_taken='User suspended for 7 days'
            )
            
        elif action == 'REMOVE':
            AIFlag.objects.create(
                user=user,
                flag_type='fraud_suspicion',
                severity='critical',
                description='Recommended for removal by AI',
                ai_reasoning=ai_analysis
            )
        
        return {
            'status': 'success',
            'user_id': user_id,
            'action': action,
            'score': reputation.score
        }
        
    except Exception as e:
        return {
            'status': 'error',
            'user_id': user_id,
            'error': str(e)
        }


@shared_task
def batch_reputation_monitoring():
    """
    Run reputation monitoring for all active mechanics and delivery personnel
    """
    users = User.objects.filter(
        role__in=['mechanic', 'delivery_rider'],
        is_active=True
    )
    
    results = []
    for user in users:
        result = monitor_user_reputation.delay(user.id)
        results.append(result.id)
    
    return {
        'status': 'success',
        'monitored_users': users.count(),
        'task_ids': results
    }


@shared_task
def detect_fraud_in_transactions(user_id: int):
    """
    Detect fraud patterns in user transactions
    """
    try:
        user = User.objects.get(id=user_id)
        from payments.models import Payment
        
        # Get recent transactions
        transactions = Payment.objects.filter(user=user).order_by('-created_at')[:50]
        
        transaction_history = []
        for payment in transactions:
            transaction_history.append({
                'amount': float(payment.amount),
                'timestamp': payment.created_at.isoformat(),
                'status': payment.status,
                'method': payment.payment_method,
            })
        
        # Analyze with AI
        fraud_analysis = groq_client.detect_fraud_patterns(transaction_history)
        
        if fraud_analysis.get('fraud_detected'):
            AIFlag.objects.create(
                user=user,
                flag_type='fraud_suspicion',
                severity='critical' if fraud_analysis.get('confidence', 0) > 80 else 'high',
                description=fraud_analysis.get('reasoning', 'Suspicious transaction patterns'),
                ai_reasoning=fraud_analysis,
                action_taken='Account flagged for manual review'
            )
            
            # Suspend if high confidence
            if fraud_analysis.get('confidence', 0) > 90:
                reputation = ReputationScore.objects.get(user=user)
                reputation.auto_suspend(reason="Suspected fraud - Auto-suspended", days=14)
        
        return {
            'status': 'success',
            'user_id': user_id,
            'fraud_detected': fraud_analysis.get('fraud_detected'),
            'confidence': fraud_analysis.get('confidence')
        }
        
    except Exception as e:
        return {
            'status': 'error',
            'user_id': user_id,
            'error': str(e)
        }
