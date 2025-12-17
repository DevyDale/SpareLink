# 🏗️ CARSPHERE System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           CARSPHERE SYSTEM ARCHITECTURE                      │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                              CLIENT LAYER                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐         │
│  │   Flutter App    │  │  Merchant Web    │  │   Admin Panel    │         │
│  │   (iOS/Android)  │  │    Dashboard     │  │  (Django Admin)  │         │
│  │                  │  │                  │  │                  │         │
│  │  • Home/Map      │  │  • Analytics     │  │  • User Mgmt     │         │
│  │  • Products      │  │  • Products      │  │  • AI Flags      │         │
│  │  • Cart/Checkout │  │  • Team Mgmt     │  │  • Verifications │         │
│  │  • Chat          │  │  • Orders        │  │  • Subscriptions │         │
│  │  • GPS Tracking  │  │  • Subscriptions │  │                  │         │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘         │
│           │                     │                      │                    │
└───────────┼─────────────────────┼──────────────────────┼────────────────────┘
            │                     │                      │
            └─────────────────────┴──────────────────────┘
                                  │
                             HTTPS/WSS
                                  │
┌─────────────────────────────────┼────────────────────────────────────────────┐
│                          API GATEWAY LAYER                                   │
├─────────────────────────────────┼────────────────────────────────────────────┤
│                                  │                                           │
│  ┌──────────────────────────────▼────────────────────────────────────┐     │
│  │                    Django REST Framework                            │     │
│  │                                                                     │     │
│  │  • JWT Authentication         • Rate Limiting                      │     │
│  │  • CORS Middleware            • Error Handling                     │     │
│  │  • Google OAuth               • Response Formatting                │     │
│  └──────────────────────────────┬────────────────────────────────────┘     │
│                                  │                                           │
└─────────────────────────────────┼────────────────────────────────────────────┘
                                  │
┌─────────────────────────────────┼────────────────────────────────────────────┐
│                         APPLICATION LAYER                                    │
├─────────────────────────────────┼────────────────────────────────────────────┤
│                                  │                                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   Accounts   │  │     AI       │  │   Products   │  │   Orders     │  │
│  │              │  │ Verification │  │              │  │              │  │
│  │ • Users      │  │              │  │ • Catalog    │  │ • Cart       │  │
│  │ • Auth       │  │ • Documents  │  │ • Inventory  │  │ • Checkout   │  │
│  │ • Profiles   │  │ • Reputation │  │ • Pricing    │  │ • Status     │  │
│  │ • Roles      │  │ • AI Flags   │  │ • Categories │  │ • Tracking   │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘  │
│                                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   Payments   │  │   Merchant   │  │  Mechanics   │  │   Delivery   │  │
│  │              │  │              │  │              │  │              │  │
│  │ • Stripe     │  │ • Hub Mgmt   │  │ • Profiles   │  │ • Personnel  │  │
│  │ • PayPal     │  │ • Staff      │  │ • Jobs       │  │ • GPS Track  │  │
│  │ • Flutterwave│  │ • Analytics  │  │ • Ratings    │  │ • Assignments│  │
│  │ • COD        │  │ • Subscription│  │ • Schedule   │  │ • Routes     │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘  │
│                                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │     Chat     │  │ Notifications│  │   Analytics  │  │   Reviews    │  │
│  │              │  │              │  │              │  │              │  │
│  │ • Messages   │  │ • Push       │  │ • Revenue    │  │ • Ratings    │  │
│  │ • Channels   │  │ • In-App     │  │ • Orders     │  │ • Comments   │  │
│  │ • WebSocket  │  │ • Email      │  │ • Team Perf  │  │ • Responses  │  │
│  │ • AI Bot     │  │ • SMS        │  │ • Reports    │  │ • Moderation │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘  │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                  │
┌─────────────────────────────────┼────────────────────────────────────────────┐
│                         AI & BACKGROUND JOBS LAYER                           │
├─────────────────────────────────┼────────────────────────────────────────────┤
│                                  │                                           │
│  ┌───────────────────────────────▼────────────────────────────────────┐    │
│  │                        Celery Task Queue                             │    │
│  │                                                                      │    │
│  │  ┌──────────────────┐  ┌──────────────────┐  ┌─────────────────┐  │    │
│  │  │  Document Verify │  │  Reputation Mon. │  │  Fraud Detect   │  │    │
│  │  │                  │  │                  │  │                 │  │    │
│  │  │  • OCR Extract   │  │  • Daily Scan    │  │  • Pattern Ana. │  │    │
│  │  │  • AI Analysis   │  │  • Risk Assess   │  │  • Auto-Flag    │  │    │
│  │  │  • Auto-Approve  │  │  • Auto-Suspend  │  │  • Block Users  │  │    │
│  │  └──────────────────┘  └──────────────────┘  └─────────────────┘  │    │
│  │                                                                      │    │
│  │  ┌──────────────────┐  ┌──────────────────┐  ┌─────────────────┐  │    │
│  │  │  Email Sending   │  │  Weekly Reports  │  │  Data Cleanup   │  │    │
│  │  │                  │  │                  │  │                 │  │    │
│  │  │  • Notifications │  │  • Analytics     │  │  • Old Logs     │  │    │
│  │  │  • Verifications │  │  • Invoices      │  │  • Temp Files   │  │    │
│  │  │  • Alerts        │  │  • Summaries     │  │  • Cache Clear  │  │    │
│  │  └──────────────────┘  └──────────────────┘  └─────────────────┘  │    │
│  └──────────────────────────────────────────────────────────────────┘    │
│                                                                             │
│  ┌───────────────────────────────────────────────────────────────────┐    │
│  │                        Groq AI Engine                              │    │
│  │                                                                     │    │
│  │  • Document Verification   • Reputation Analysis                   │    │
│  │  • Fraud Detection         • Chat Assistant                        │    │
│  │  • Risk Assessment         • Content Moderation                    │    │
│  └───────────────────────────────────────────────────────────────────┘    │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                  │
┌─────────────────────────────────┼────────────────────────────────────────────┐
│                            DATA LAYER                                        │
├─────────────────────────────────┼────────────────────────────────────────────┤
│                                  │                                           │
│  ┌───────────────────────────────▼────────────────────────────────────┐    │
│  │                    PostgreSQL + PostGIS (Supabase)                  │    │
│  │                                                                      │    │
│  │  • Users & Authentication        • Orders & Transactions            │    │
│  │  • Products & Inventory          • Payments & Subscriptions         │    │
│  │  • Verification Records          • AI Flags & Reputation            │    │
│  │  • Chat Messages                 • Analytics Data                   │    │
│  │  • GPS Locations (GIS)           • Reviews & Ratings                │    │
│  └──────────────────────────────────────────────────────────────────┘    │
│                                                                             │
│  ┌───────────────────────────────────────────────────────────────────┐    │
│  │                         Redis Cache                                │    │
│  │                                                                     │    │
│  │  • Session Storage               • Celery Broker                   │    │
│  │  • Cache Layer                   • WebSocket State                 │    │
│  │  • Rate Limiting                 • Real-time Data                  │    │
│  └───────────────────────────────────────────────────────────────────┘    │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                  │
┌─────────────────────────────────┼────────────────────────────────────────────┐
│                        EXTERNAL SERVICES                                     │
├─────────────────────────────────┼────────────────────────────────────────────┤
│                                  │                                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   Cloudinary │  │   OneSignal  │  │    Sentry    │  │   Google     │  │
│  │              │  │              │  │              │  │   Services   │  │
│  │ • Images     │  │ • Push Notif │  │ • Error Track│  │              │  │
│  │ • Documents  │  │ • iOS/Android│  │ • Performance│  │ • OAuth 2.0  │  │
│  │ • Storage    │  │ • Web Push   │  │ • Monitoring │  │ • Maps API   │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘  │
│                                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │    Stripe    │  │    PayPal    │  │ Flutterwave  │  │  Email/SMS   │  │
│  │              │  │              │  │              │  │   Services   │  │
│  │ • Payments   │  │ • Payments   │  │ • Payments   │  │              │  │
│  │ • Webhooks   │  │ • Webhooks   │  │ • Webhooks   │  │ • SendGrid   │  │
│  │ • Subscript. │  │ • Refunds    │  │ • Mobile $   │  │ • Twilio     │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘  │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘


════════════════════════════════════════════════════════════════════════════════
                              KEY WORKFLOWS
════════════════════════════════════════════════════════════════════════════════

┌─────────────────────────────────────────────────────────────────────────────┐
│  1. USER REGISTRATION & VERIFICATION                                        │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   User Sign Up (Google/Email)                                               │
│         │                                                                    │
│         ├──► Create Account                                                 │
│         │                                                                    │
│         ├──► Choose Role (Customer/Merchant/Mechanic/Delivery)              │
│         │                                                                    │
│         ├──► Upload Documents (if Mechanic/Delivery)                        │
│         │         │                                                          │
│         │         ├──► Celery Task: OCR Extract                             │
│         │         │                                                          │
│         │         ├──► Groq AI: Analyze Document                            │
│         │         │         │                                                │
│         │         │         ├──► Confidence > 85% → Auto-Approve ✅         │
│         │         │         │                                                │
│         │         │         └──► Confidence < 85% → Manual Review ⚠️         │
│         │         │                                                          │
│         │         └──► Update User Status                                   │
│         │                                                                    │
│         └──► Send Welcome Email + Push Notification                         │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│  2. ORDER PLACEMENT & FULFILLMENT                                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   Customer Browses Products                                                 │
│         │                                                                    │
│         ├──► Add to Cart                                                    │
│         │                                                                    │
│         ├──► Checkout                                                       │
│         │         │                                                          │
│         │         ├──► Select Payment Method                                │
│         │         │     (Stripe/PayPal/Flutterwave/COD)                     │
│         │         │                                                          │
│         │         ├──► Process Payment                                      │
│         │         │         │                                                │
│         │         │         ├──► Payment Successful ✅                       │
│         │         │         │                                                │
│         │         │         └──► Create Order                               │
│         │         │                                                          │
│         │         └──► Notify Merchant                                      │
│         │                                                                    │
│         ├──► Merchant Confirms Order                                        │
│         │                                                                    │
│         ├──► Assign Mechanic/Delivery Person                                │
│         │                                                                    │
│         ├──► Start GPS Tracking (Real-time)                                 │
│         │         │                                                          │
│         │         └──► Customer sees live location on map                   │
│         │                                                                    │
│         ├──► Complete Delivery/Service                                      │
│         │                                                                    │
│         ├──► Customer Rates & Reviews                                       │
│         │                                                                    │
│         └──► Trigger AI Reputation Update                                   │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│  3. AI REPUTATION MONITORING (Daily)                                        │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   Celery Beat (2 AM Daily)                                                  │
│         │                                                                    │
│         ├──► Scan All Active Mechanics/Delivery Personnel                   │
│         │                                                                    │
│         ├──► Gather Performance Data                                        │
│         │     • Total Jobs                                                  │
│         │     • Completion Rate                                             │
│         │     • Average Rating                                              │
│         │     • Customer Complaints                                         │
│         │     • Late Deliveries                                             │
│         │                                                                    │
│         ├──► Send to Groq AI for Analysis                                   │
│         │         │                                                          │
│         │         ├──► Risk Level: LOW → No Action ✅                        │
│         │         │                                                          │
│         │         ├──► Risk Level: MEDIUM → Issue Warning ⚠️                 │
│         │         │     • Create AI Flag                                    │
│         │         │     • Notify Merchant Admin                             │
│         │         │                                                          │
│         │         ├──► Risk Level: HIGH → Auto-Suspend (7 days) 🚫          │
│         │         │     • Disable account temporarily                       │
│         │         │     • Send notification                                 │
│         │         │     • Create AI Flag                                    │
│         │         │                                                          │
│         │         └──► Risk Level: CRITICAL → Recommend Removal ❌          │
│         │               • Flag for admin review                             │
│         │               • Send urgent notification                          │
│         │                                                                    │
│         └──► Update Reputation Scores                                       │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘


════════════════════════════════════════════════════════════════════════════════
                         TECHNOLOGY STACK SUMMARY
════════════════════════════════════════════════════════════════════════════════

Backend:        Django 4.2 + Django REST Framework
Database:       PostgreSQL + PostGIS (Supabase)
Cache/Queue:    Redis + Celery
Real-time:      Django Channels + WebSocket
AI Engine:      Groq API (Llama 3.3 70B)
Auth:           JWT + Google OAuth 2.0
Payments:       Stripe + PayPal + Flutterwave
Media:          Cloudinary
Notifications:  OneSignal
Monitoring:     Sentry
Frontend:       Flutter (iOS/Android)
Maps:           Google Maps API

════════════════════════════════════════════════════════════════════════════════
