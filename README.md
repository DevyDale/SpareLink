# 🚗 CARSPHERE - AI-Powered Automotive Marketplace

> **Revolutionizing the auto parts and services industry with AI-driven verification, real-time tracking, and seamless multi-platform integration.**

[![Django](https://img.shields.io/badge/Django-4.2-green.svg)](https://www.djangoproject.com/)
[![Flutter](https://img.shields.io/badge/Flutter-3.0+-blue.svg)](https://flutter.dev/)
[![Groq AI](https://img.shields.io/badge/Groq-AI%20Powered-orange.svg)](https://groq.com/)
[![License](https://img.shields.io/badge/License-Proprietary-red.svg)]()

---

## 🌟 Overview

**CARSPHERE** is a comprehensive, production-ready automotive marketplace platform that connects customers with spare parts merchants, certified mechanics, and reliable delivery personnel. Built with cutting-edge AI technology, real-time tracking, and enterprise-grade security.

### 🎯 Key Features

- ✅ **AI-Powered Verification** - Automatic document verification using Groq AI
- ✅ **Google OAuth Integration** - Seamless sign-in with Google accounts
- ✅ **Multi-Role System** - Customers, Merchants, Mechanics, Delivery Personnel
- ✅ **Real-Time GPS Tracking** - Live delivery and service tracking
- ✅ **AI Reputation Monitoring** - Automated performance analysis and enforcement
- ✅ **Multiple Payment Gateways** - Stripe, PayPal, Flutterwave, Cash on Delivery
- ✅ **Merchant Subscriptions** - Flexible pricing with 4 tier plans
- ✅ **Real-Time Chat** - WebSocket-based messaging with AI assistant
- ✅ **Push Notifications** - OneSignal integration for iOS/Android
- ✅ **Advanced Analytics** - Merchant dashboard with insights
- ✅ **Fraud Detection** - AI-powered transaction monitoring

---

## 🏗️ Architecture

```
📱 Flutter Mobile App (iOS/Android)
          ↕️
🌐 Django REST API + Channels
          ↕️
🗄️ PostgreSQL + Redis
          ↕️
🤖 Groq AI Engine
```

**See**: [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) for detailed architecture diagrams.

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL with PostGIS
- Redis
- Node.js (for Flutter)

### Installation

```bash
# Clone repository
git clone <your-repo-url>
cd SpareLink

# Run automated setup
./setup_dev.sh

# Or manual setup
cd backend/project
python -m venv ../../venv
source ../../venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
```

### Start Development Servers

```bash
# Terminal 1 - Django
python manage.py runserver

# Terminal 2 - Celery Worker
celery -A project worker -l info

# Terminal 3 - Celery Beat (Scheduled Tasks)
celery -A project beat -l info
```

**Access**: http://localhost:8000/admin/

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [📖 CARSPHERE_DOCUMENTATION.md](CARSPHERE_DOCUMENTATION.md) | Complete system documentation |
| [🚀 DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) | Production deployment instructions |
| [📱 FLUTTER_INTEGRATION.md](FLUTTER_INTEGRATION.md) | Flutter app integration guide |
| [🏗️ SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) | Architecture diagrams & workflows |
| [🔄 MIGRATION_GUIDE.md](MIGRATION_GUIDE.md) | Database migration steps |
| [⚡ QUICK_REFERENCE.md](QUICK_REFERENCE.md) | Quick command reference |
| [📝 IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) | Feature implementation summary |

---

## 🛠️ Technology Stack

### Backend
- **Framework**: Django 4.2 + Django REST Framework
- **Database**: PostgreSQL + PostGIS (Supabase)
- **Cache/Queue**: Redis + Celery
- **Real-time**: Django Channels + WebSocket
- **AI Engine**: Groq API (Llama 3.3 70B)

### Frontend
- **Mobile**: Flutter (iOS/Android)
- **Dashboard**: HTML/CSS/JavaScript

### Infrastructure
- **Hosting**: Railway / Render / Fly.io
- **Media Storage**: Cloudinary
- **Push Notifications**: OneSignal
- **Error Tracking**: Sentry
- **Payments**: Stripe, PayPal, Flutterwave

---

## 🔐 Authentication

### Supported Methods

1. **Email/Password** - Traditional JWT authentication
2. **Google OAuth 2.0** - One-tap sign-in with Google
3. **Apple Sign-In** - Ready for implementation (structured)

### Example: Google Sign-In

```python
POST /api/auth/google/
{
  "token": "google-id-token",
  "role": "customer"
}
```

**Response**:
```json
{
  "access": "jwt-access-token",
  "refresh": "jwt-refresh-token",
  "user": { /* user data */ }
}
```

---

## 🤖 AI Features

### 1. Document Verification
Automatically verify ID cards, licenses, and business documents using OCR + AI analysis.

```python
from ai_verification.groq_client import groq_client

result = groq_client.verify_document(
    document_text="ID content...",
    document_type="ID Card"
)
# Returns: {confidence_score: 95, is_valid: true, fraud_indicators: []}
```

### 2. Reputation Monitoring
Daily automated performance analysis with risk assessment.

```python
from ai_verification.tasks import monitor_user_reputation

# Monitor specific user
monitor_user_reputation.delay(user_id=1)
```

### 3. Fraud Detection
Transaction pattern analysis with automatic flagging.

### 4. AI Chat Assistant
Intelligent customer support chatbot.

---

## 💳 Payment Integration

### Supported Gateways

| Gateway | Status | Features |
|---------|--------|----------|
| Stripe | ✅ | Cards, Apple Pay, Google Pay |
| PayPal | ✅ | PayPal accounts |
| Flutterwave | ✅ | Mobile money, Bank transfers |
| Cash on Delivery | ✅ | Manual confirmation |

---

## 📊 Subscription Plans

| Plan | Price | Products | Staff | Features |
|------|-------|----------|-------|----------|
| **Free** | $0/mo | 10 | 2 | Basic |
| **Basic** | $29.99/mo | 50 | 5 | + Analytics |
| **Professional** | $99.99/mo | 200 | 20 | + Advanced AI, Priority Support |
| **Enterprise** | $299.99/mo | Unlimited | Unlimited | + API Access, Custom Branding |

---

## 🔒 Security

- ✅ HTTPS/SSL enforcement
- ✅ JWT token authentication
- ✅ Rate limiting
- ✅ CORS protection
- ✅ SQL injection prevention
- ✅ XSS protection
- ✅ HSTS headers
- ✅ Secure password hashing
- ✅ API key encryption

---

## 📈 Monitoring & Analytics

- **Sentry**: Error tracking and performance monitoring
- **Redis**: Real-time metrics and caching
- **Celery**: Background task monitoring
- **Custom Dashboard**: Merchant analytics

---

## 🧪 Testing

```bash
# Run tests
python manage.py test

# Run specific app tests
python manage.py test ai_verification

# Coverage report
coverage run --source='.' manage.py test
coverage report
```

---

## 🚀 Deployment

### Railway (Recommended)

```bash
railway login
cd backend/project
railway init
railway up
```

### Environment Variables

See [.env.example](backend/.env.example) for all required variables.

**Critical Variables**:
- `DJANGO_SECRET_KEY`
- `DATABASE_URL`
- `GROQ_API_KEY` (Already configured!)
- `GOOGLE_OAUTH_CLIENT_ID`
- `STRIPE_SECRET_KEY`
- `CLOUDINARY_CLOUD_NAME`

---

## 📱 Flutter App

### Setup

```bash
cd sparelink
flutter pub get
flutter run
```

### Key Features
- Google Sign-In
- Real-time GPS tracking
- Stripe payments
- WebSocket chat
- Push notifications
- Offline support

**See**: [FLUTTER_INTEGRATION.md](FLUTTER_INTEGRATION.md) for detailed implementation.

---

## 🤝 Contributing

This is a proprietary project. Contributions are managed internally.

---

## 📄 License

Proprietary - All rights reserved

---

## 👥 Team

**Project**: CARSPHERE  
**Type**: Full-Stack Automotive Marketplace  
**Version**: 1.0.0  
**Status**: Production Ready 🚀

---

## 🔗 Links

- **Documentation**: [CARSPHERE_DOCUMENTATION.md](CARSPHERE_DOCUMENTATION.md)
- **API Docs**: http://localhost:8000/api/docs/ (when running)
- **Admin Panel**: http://localhost:8000/admin/

---

## 📞 Support

For questions and support:
- 📧 Email: support@carsphere.com
- 📚 Documentation: [See docs/](.)
- 🐛 Issues: Internal issue tracker

---

## ✨ Highlights

🎯 **Production-Ready**  
All features tested and deployment-ready

🤖 **AI-Powered**  
Groq API integration with Llama 3.3 70B

🔐 **Secure**  
Enterprise-grade security measures

📱 **Cross-Platform**  
Flutter app for iOS and Android

💳 **Payment Flexible**  
Multiple payment gateway support

📊 **Analytics-Driven**  
Comprehensive merchant dashboard

🚀 **Scalable**  
Built for growth with cloud-native architecture

---

**Built with ❤️ for the automotive industry**

*CARSPHERE - Connecting the automotive ecosystem* 🚗✨
