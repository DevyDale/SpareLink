# 🚀 CARSPHERE Quick Reference Card

## 📋 Essential Commands

### Development Setup
```bash
# Quick setup
./setup_dev.sh

# Manual setup
cd backend/project
python -m venv ../../venv
source ../../venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
```

### Start Services
```bash
# Terminal 1 - Django
python manage.py runserver

# Terminal 2 - Celery Worker
celery -A project worker -l info

# Terminal 3 - Celery Beat
celery -A project beat -l info

# Terminal 4 - Redis (if not running)
redis-server
```

---

## 🔑 Critical Environment Variables

```env
# Core
DJANGO_SECRET_KEY=<generate-strong-key>
DEBUG=False
ALLOWED_HOSTS=localhost,yourdomain.com

# Database
DATABASE_URL=postgresql://user:pass@host:6543/postgres

# AI
GROQ_API_KEY=YOUR_GROQ_API_KEY

# Google OAuth
GOOGLE_OAUTH_CLIENT_ID=<your-client-id>
GOOGLE_OAUTH_CLIENT_SECRET=<your-secret>

# Payments
STRIPE_SECRET_KEY=<your-key>
PAYPAL_CLIENT_ID=<your-id>
FLUTTERWAVE_SECRET_KEY=<your-key>

# Media & Notifications
CLOUDINARY_CLOUD_NAME=<your-cloud>
CLOUDINARY_API_KEY=<your-key>
ONESIGNAL_APP_ID=<your-app-id>

# Monitoring
SENTRY_DSN=<your-dsn>
```

---

## 🌐 API Endpoints Quick Reference

### Authentication
```
POST   /api/auth/register/              # Sign up
POST   /api/auth/google/                # Google Sign-In
POST   /api/auth/token/                 # Login (JWT)
POST   /api/auth/token/refresh/         # Refresh token
GET    /api/auth/me/                    # Current user
```

### AI Verification
```
POST   /api/ai/verifications/submit_document/        # Submit doc
GET    /api/ai/verifications/                        # List all
POST   /api/ai/verifications/{id}/approve/           # Approve
GET    /api/ai/reputation/my_reputation/             # My score
GET    /api/ai/flags/unresolved/                     # Active flags
```

### Products & Orders
```
GET    /api/products/                   # List products
POST   /api/products/                   # Create product
GET    /api/products/{id}/              # Product detail
POST   /api/orders/                     # Create order
GET    /api/orders/                     # List orders
```

### Payments
```
POST   /api/payments/stripe/create/     # Create Stripe payment
POST   /api/payments/paypal/create/     # Create PayPal payment
POST   /api/payments/verify/            # Verify payment
```

---

## 🤖 AI Features

### Document Verification
```python
from ai_verification.groq_client import groq_client

result = groq_client.verify_document(
    document_text="ID content...",
    document_type="ID Card"
)
# Returns: confidence_score, is_valid, fraud_indicators
```

### Reputation Analysis
```python
result = groq_client.analyze_reputation({
    'total_jobs': 100,
    'completed_jobs': 95,
    'average_rating': 4.5
})
# Returns: risk_level, recommended_action
```

### Fraud Detection
```python
result = groq_client.detect_fraud_patterns(transactions)
# Returns: fraud_detected, confidence, patterns
```

---

## 📊 Database Models Overview

### Core Models
- **User** - Multi-role users with Google OAuth
- **VerificationRecord** - Document verification tracking
- **ReputationScore** - Performance monitoring
- **AIFlag** - AI-generated alerts
- **SubscriptionPlan** - Merchant plans
- **MerchantSubscription** - Active subscriptions

### Check User Stats
```python
from accounts.models import User
from ai_verification.models import ReputationScore

user = User.objects.get(email='user@example.com')
reputation = ReputationScore.objects.get(user=user)

print(f"Score: {reputation.score}")
print(f"Jobs: {reputation.total_jobs}")
print(f"Rating: {reputation.average_rating}")
```

---

## 🔧 Common Tasks

### Create Subscription Plans
```bash
python manage.py shell
# Then paste code from MIGRATION_GUIDE.md
```

### Trigger AI Monitoring
```python
from ai_verification.tasks import monitor_user_reputation

# Monitor specific user
monitor_user_reputation.delay(user_id=1)

# Monitor all users
from ai_verification.tasks import batch_reputation_monitoring
batch_reputation_monitoring.delay()
```

### Check Celery Tasks
```bash
# List active tasks
celery -A project inspect active

# See task results
celery -A project inspect stats
```

---

## 🐛 Debugging

### Check Logs
```bash
# Django logs
tail -f backend/project/logs/django.log

# Celery logs
tail -f backend/project/logs/celery.log
```

### Django Shell
```python
python manage.py shell

# Test API
from django.test.utils import setup_test_environment
setup_test_environment()

# Test Google Auth
from accounts.google_auth import GoogleAuthHandler
handler = GoogleAuthHandler()
```

### Test AI
```python
from ai_verification.groq_client import groq_client

# Test connection
result = groq_client.generate_chat_response("Hello!")
print(result)
```

---

## 📱 Flutter Integration

### Essential Code Snippets

**Auth Service**
```dart
final result = await AuthService().signInWithGoogle();
```

**API Call**
```dart
final products = await ApiService().getProducts();
```

**Payment**
```dart
final success = await PaymentService().createPayment(99.99);
```

**WebSocket Chat**
```dart
ChatService().connect(conversationId, token);
ChatService().sendMessage("Hello!");
```

---

## 🚀 Deployment Checklist

**Pre-Deploy**
- [ ] DEBUG=False
- [ ] Update ALLOWED_HOSTS
- [ ] Secure SECRET_KEY
- [ ] Configure Cloudinary
- [ ] Set up Sentry
- [ ] Test AI features
- [ ] Test payments

**Deploy**
- [ ] Railway/Render setup
- [ ] Database migration
- [ ] Static files collected
- [ ] Workers deployed
- [ ] Redis configured
- [ ] SSL enabled

**Post-Deploy**
- [ ] Create superuser
- [ ] Load subscription plans
- [ ] Test all endpoints
- [ ] Monitor errors
- [ ] Set up backups

---

## 📞 Support Resources

- **Main Docs**: `CARSPHERE_DOCUMENTATION.md`
- **Deployment**: `DEPLOYMENT_GUIDE.md`
- **Flutter**: `FLUTTER_INTEGRATION.md`
- **Architecture**: `SYSTEM_ARCHITECTURE.md`
- **Migration**: `MIGRATION_GUIDE.md`

---

## ⚡ Performance Tips

1. **Use Redis caching** for frequently accessed data
2. **Optimize queries** with select_related/prefetch_related
3. **Enable Cloudinary** for media in production
4. **Monitor with Sentry** for bottlenecks
5. **Scale Celery workers** for heavy AI processing

---

## 🔒 Security Reminders

- ✅ Always use HTTPS in production
- ✅ Keep Django & dependencies updated
- ✅ Rotate secrets regularly
- ✅ Monitor failed login attempts
- ✅ Review AI flags daily
- ✅ Backup database regularly

---

## 🎯 Quick Stats

```python
# Get system stats
from accounts.models import User
from order.models import Order
from ai_verification.models import ReputationScore, AIFlag

print(f"Total Users: {User.objects.count()}")
print(f"Total Orders: {Order.objects.count()}")
print(f"Flagged Users: {AIFlag.objects.filter(is_resolved=False).count()}")
print(f"Avg Reputation: {ReputationScore.objects.aggregate(Avg('score'))}")
```

---

**CARSPHERE - Built for Scale, Powered by AI** 🚗✨

**Version**: 1.0.0  
**Last Updated**: December 2025  
**Status**: Production Ready 🚀
