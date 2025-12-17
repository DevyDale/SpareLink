# 🔄 CARSPHERE Migration Guide

## Run These Commands to Complete Setup

### Step 1: Create AI Verification App Migrations

```bash
cd /Users/yigamatthew/Downloads/projects/SpareLink/backend/project

# Make migrations for new AI verification app
python manage.py makemigrations ai_verification

# Make migrations for updated accounts model
python manage.py makemigrations accounts

# Apply all migrations
python manage.py migrate
```

### Step 2: Create Subscription Plans

```bash
python manage.py shell
```

Then paste this code:

```python
from merchant.subscription_models import SubscriptionPlan

# Free Plan
SubscriptionPlan.objects.create(
    name="Free Starter",
    plan_type="free",
    price=0,
    billing_cycle="monthly",
    max_products=10,
    max_staff=2,
    max_mechanics=1,
    max_delivery_personnel=1,
    has_analytics=False,
    has_priority_support=False,
    has_advanced_ai=False,
    has_api_access=False,
    has_custom_branding=False
)

# Basic Plan
SubscriptionPlan.objects.create(
    name="Basic Business",
    plan_type="basic",
    price=29.99,
    billing_cycle="monthly",
    max_products=50,
    max_staff=5,
    max_mechanics=3,
    max_delivery_personnel=3,
    has_analytics=True,
    has_priority_support=False,
    has_advanced_ai=False,
    has_api_access=False,
    has_custom_branding=False
)

# Professional Plan
SubscriptionPlan.objects.create(
    name="Professional",
    plan_type="professional",
    price=99.99,
    billing_cycle="monthly",
    max_products=200,
    max_staff=20,
    max_mechanics=10,
    max_delivery_personnel=10,
    has_analytics=True,
    has_priority_support=True,
    has_advanced_ai=True,
    has_api_access=True,
    has_custom_branding=False
)

# Enterprise Plan
SubscriptionPlan.objects.create(
    name="Enterprise",
    plan_type="enterprise",
    price=299.99,
    billing_cycle="monthly",
    max_products=999999,
    max_staff=999999,
    max_mechanics=999999,
    max_delivery_personnel=999999,
    has_analytics=True,
    has_priority_support=True,
    has_advanced_ai=True,
    has_api_access=True,
    has_custom_branding=True
)

print("✅ All subscription plans created!")
exit()
```

### Step 3: Create Superuser

```bash
python manage.py createsuperuser
```

### Step 4: Test the Setup

```bash
# Start Django server
python manage.py runserver

# In another terminal, start Celery worker
celery -A project worker -l info

# In another terminal, start Celery Beat
celery -A project beat -l info
```

### Step 5: Access Admin Panel

Open: http://localhost:8000/admin/

Login with your superuser credentials.

You should see these new models:
- AI Verification
  - Verification Records
  - Reputation Scores
  - AI Flags
- Merchant
  - Subscription Plans
  - Merchant Subscriptions

### Step 6: Test Google OAuth

1. Go to Google Cloud Console
2. Create OAuth 2.0 Client ID
3. Add to `.env`:
   ```
   GOOGLE_OAUTH_CLIENT_ID=your-id.apps.googleusercontent.com
   GOOGLE_OAUTH_CLIENT_SECRET=your-secret
   ```
4. Test endpoint: `POST /api/auth/google/`

### Step 7: Test AI Verification

```bash
python manage.py shell
```

```python
from ai_verification.groq_client import groq_client

# Test document verification
result = groq_client.verify_document(
    "John Doe\nID: 123456789\nExpiry: 2025-12-31",
    "ID Card"
)

print(result)
# Should return AI analysis with confidence score

# Test reputation analysis
user_data = {
    'total_jobs': 50,
    'completed_jobs': 48,
    'cancelled_jobs': 2,
    'average_rating': 4.5,
    'recent_ratings': [5, 4, 5, 4, 5]
}

result = groq_client.analyze_reputation(user_data)
print(result)
# Should return AI recommendation

exit()
```

### Step 8: Verify Celery Tasks

```bash
python manage.py shell
```

```python
from ai_verification.tasks import batch_reputation_monitoring

# Trigger reputation monitoring
result = batch_reputation_monitoring.delay()
print(f"Task ID: {result.id}")

exit()
```

Check Celery worker logs to see task execution.

---

## Quick Commands Reference

```bash
# Make migrations
python manage.py makemigrations
python manage.py migrate

# Run server
python manage.py runserver

# Start Celery
celery -A project worker -l info
celery -A project beat -l info

# Django shell
python manage.py shell

# Create superuser
python manage.py createsuperuser

# Collect static
python manage.py collectstatic

# Check deployment readiness
python manage.py check --deploy
```

---

## Troubleshooting

### Issue: "No module named 'ai_verification'"
**Solution**: Make sure the app is in `INSTALLED_APPS` in settings.py (already added)

### Issue: "ImportError: cannot import name 'groq'"
**Solution**: Install requirements again
```bash
pip install -r requirements.txt
```

### Issue: Celery not running tasks
**Solution**: Make sure Redis is running
```bash
# macOS
brew services start redis

# Check if Redis is running
redis-cli ping
# Should return: PONG
```

### Issue: Google OAuth not working
**Solution**: 
1. Check Client ID in `.env`
2. Verify authorized redirect URIs in Google Console
3. Make sure you're using the ID token, not access token

### Issue: AI verification returning errors
**Solution**: 
1. Check Groq API key in `.env`
2. Verify internet connection
3. Check Celery worker logs

---

## Testing Checklist

- [ ] Migrations run successfully
- [ ] Admin panel accessible
- [ ] Subscription plans created
- [ ] Google OAuth endpoint responds
- [ ] AI verification works
- [ ] Celery tasks execute
- [ ] Redis connection working
- [ ] Database queries working
- [ ] Static files served

---

## Next: Deploy to Production

See `DEPLOYMENT_GUIDE.md` for detailed deployment instructions.

---

**You're all set! 🎉**
