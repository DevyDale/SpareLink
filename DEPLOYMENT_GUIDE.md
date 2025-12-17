# 🚀 CARSPHERE - Production Deployment Guide

## Deployment Options

### Option 1: Railway (Recommended)

#### 1. Install Railway CLI
```bash
npm install -g @railway/cli
```

#### 2. Login to Railway
```bash
railway login
```

#### 3. Initialize Project
```bash
cd backend/project
railway init
```

#### 4. Add Environment Variables
```bash
# In Railway dashboard, add all variables from .env.example
# Critical variables:
- DATABASE_URL (Railway PostgreSQL)
- REDIS_URL (Railway Redis)
- DJANGO_SECRET_KEY
- GROQ_API_KEY
- GOOGLE_OAUTH_CLIENT_ID
- GOOGLE_OAUTH_CLIENT_SECRET
- STRIPE_SECRET_KEY
- CLOUDINARY_* (all 3)
- ALLOWED_HOSTS
```

#### 5. Deploy
```bash
railway up
```

#### 6. Run Migrations
```bash
railway run python manage.py migrate
railway run python manage.py createsuperuser
```

---

### Option 2: Render

#### 1. Create New Web Service
- Connect your GitHub repository
- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn project.wsgi:application`

#### 2. Add Environment Variables
Add all from `.env.example` in Render dashboard

#### 3. Add PostgreSQL Database
- Create new PostgreSQL database in Render
- Copy `DATABASE_URL` to environment variables

#### 4. Add Redis Instance
- Create Redis instance in Render
- Copy `REDIS_URL` to environment variables

#### 5. Add Background Worker (for Celery)
- Create new Background Worker
- Start Command: `celery -A project worker -l info`

#### 6. Add Celery Beat (Scheduled Tasks)
- Create another Background Worker
- Start Command: `celery -A project beat -l info`

---

### Option 3: Fly.io

#### 1. Install Fly CLI
```bash
curl -L https://fly.io/install.sh | sh
```

#### 2. Login
```bash
fly auth login
```

#### 3. Launch App
```bash
cd backend/project
fly launch
```

#### 4. Create Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    gdal-bin \
    libgeos-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . .

# Collect static files
RUN python manage.py collectstatic --noinput

# Run migrations and start server
CMD python manage.py migrate && \
    gunicorn project.wsgi:application --bind 0.0.0.0:$PORT
```

#### 5. Deploy
```bash
fly deploy
```

---

## Database Setup (Supabase)

### 1. Create Project
- Go to [supabase.com](https://supabase.com)
- Create new project
- Note the connection string

### 2. Enable PostGIS
```sql
CREATE EXTENSION IF NOT EXISTS postgis;
```

### 3. Update DATABASE_URL
```
DATABASE_URL=postgresql://user:pass@host:6543/postgres?sslmode=require
```

---

## Redis Setup

### Option 1: Upstash (Free)
1. Go to [upstash.com](https://upstash.com)
2. Create Redis database
3. Copy Redis URL

### Option 2: Redis Cloud
1. Go to [redis.com](https://redis.com)
2. Create free database
3. Copy connection URL

---

## Cloudinary Setup

### 1. Create Account
- Go to [cloudinary.com](https://cloudinary.com)
- Sign up for free account

### 2. Get Credentials
```
CLOUDINARY_CLOUD_NAME=your-cloud-name
CLOUDINARY_API_KEY=your-api-key
CLOUDINARY_API_SECRET=your-api-secret
```

---

## OneSignal Setup (Push Notifications)

### 1. Create App
- Go to [onesignal.com](https://onesignal.com)
- Create new app
- Configure for iOS and Android

### 2. Get Credentials
```
ONESIGNAL_APP_ID=your-app-id
ONESIGNAL_REST_API_KEY=your-rest-api-key
```

---

## Google OAuth Setup

### 1. Create Project
- Go to [console.cloud.google.com](https://console.cloud.google.com)
- Create new project

### 2. Enable APIs
- Enable Google+ API
- Enable Google OAuth2 API

### 3. Create OAuth Client
- Go to Credentials
- Create OAuth 2.0 Client ID
- Add authorized redirect URIs:
  - `https://yourdomain.com/api/auth/google/callback/`
  - `http://localhost:8000/api/auth/google/callback/` (dev)

### 4. Get Credentials
```
GOOGLE_OAUTH_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_OAUTH_CLIENT_SECRET=your-client-secret
```

---

## Payment Gateway Setup

### Stripe
1. Go to [stripe.com](https://stripe.com)
2. Get API keys from Dashboard
3. Set up webhooks: `https://yourdomain.com/api/payments/stripe/webhook/`

### PayPal
1. Go to [developer.paypal.com](https://developer.paypal.com)
2. Create app
3. Get Client ID and Secret

### Flutterwave
1. Go to [flutterwave.com](https://flutterwave.com)
2. Create account
3. Get API keys

---

## SSL/HTTPS Setup

### Using Cloudflare (Free)
1. Add domain to Cloudflare
2. Update nameservers
3. Enable SSL (Flexible or Full)
4. Enable Always Use HTTPS

### Using Let's Encrypt (If self-hosting)
```bash
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

---

## Monitoring Setup

### Sentry
1. Go to [sentry.io](https://sentry.io)
2. Create project
3. Get DSN
4. Add to environment variables

---

## Domain Setup

### 1. Purchase Domain
- Namecheap, GoDaddy, or Google Domains

### 2. Configure DNS
```
Type    Name    Value
A       @       your-server-ip
A       www     your-server-ip
CNAME   api     your-backend-url
```

### 3. Update ALLOWED_HOSTS
```python
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com', 'api.yourdomain.com']
```

---

## Pre-Deployment Checklist

- [ ] Set `DEBUG=False`
- [ ] Update `ALLOWED_HOSTS`
- [ ] Secure `DJANGO_SECRET_KEY`
- [ ] Configure database backup
- [ ] Set up Cloudinary
- [ ] Configure Sentry
- [ ] Test Google OAuth
- [ ] Test payment gateways
- [ ] Set up SSL/HTTPS
- [ ] Configure CORS properly
- [ ] Enable rate limiting
- [ ] Set up monitoring
- [ ] Create superuser
- [ ] Load initial data (subscription plans)
- [ ] Test AI verification
- [ ] Test push notifications
- [ ] Test real-time chat
- [ ] Test GPS tracking

---

## Post-Deployment Tasks

### 1. Create Subscription Plans
```python
python manage.py shell

from merchant.subscription_models import SubscriptionPlan

# Free Plan
SubscriptionPlan.objects.create(
    name="Free Plan",
    plan_type="free",
    price=0,
    max_products=10,
    max_staff=2,
    max_mechanics=1,
    max_delivery_personnel=1
)

# Basic Plan
SubscriptionPlan.objects.create(
    name="Basic Plan",
    plan_type="basic",
    price=29.99,
    max_products=50,
    max_staff=5,
    max_mechanics=3,
    max_delivery_personnel=3,
    has_analytics=True
)

# Professional Plan
SubscriptionPlan.objects.create(
    name="Professional Plan",
    plan_type="professional",
    price=99.99,
    max_products=200,
    max_staff=20,
    max_mechanics=10,
    max_delivery_personnel=10,
    has_analytics=True,
    has_priority_support=True,
    has_advanced_ai=True
)

# Enterprise Plan
SubscriptionPlan.objects.create(
    name="Enterprise Plan",
    plan_type="enterprise",
    price=299.99,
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
```

### 2. Configure Admin Site
```python
# In admin.py files, customize admin interface
ADMIN_SITE_HEADER = "CARSPHERE Administration"
ADMIN_SITE_TITLE = "CARSPHERE Admin"
```

### 3. Set Up Monitoring Alerts
- Configure Sentry alerts
- Set up uptime monitoring (UptimeRobot, Pingdom)
- Configure error notifications

---

## Backup Strategy

### Database Backups
```bash
# Automated daily backup
0 2 * * * pg_dump DATABASE_URL > backup_$(date +\%Y\%m\%d).sql
```

### Media Backups
- Cloudinary automatically handles media storage and backups

---

## Performance Optimization

1. **Enable Caching**
```python
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': REDIS_URL,
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

2. **Database Query Optimization**
- Use `select_related()` and `prefetch_related()`
- Add database indexes
- Use database connection pooling

3. **CDN for Static Files**
- Use Cloudinary for images
- Use CDN for CSS/JS (if needed)

---

## Scaling Considerations

### Horizontal Scaling
- Use load balancer (Railway/Render handle this)
- Add more worker instances for Celery
- Use Redis for session storage

### Vertical Scaling
- Upgrade server resources
- Optimize database queries
- Use database read replicas

---

## Support & Maintenance

### Regular Tasks
- Monitor error logs (Sentry)
- Check AI verification accuracy
- Review flagged users
- Update subscription plans
- Security updates
- Dependency updates

### Monthly Reviews
- Performance metrics
- Cost analysis
- User feedback
- Feature requests

---

**CARSPHERE is now production-ready! 🚀**

For support, refer to:
- [CARSPHERE_DOCUMENTATION.md](./CARSPHERE_DOCUMENTATION.md)
- Django Documentation
- Groq API Docs
