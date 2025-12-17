# 🚀 CARSPHERE - QUICK START GUIDE

## Get Up and Running in 5 Minutes

### Prerequisites
- ✅ Backend is running (`http://localhost:8000`)
- ✅ You're in the project root directory

---

## Option 1: Run Everything (Automated)

```bash
./deploy.sh
# Select option 6: "Run Development Servers"
```

This will start:
- Django backend on port 8000
- React web app on port 3000
- Instructions for Flutter

---

## Option 2: Manual Setup

### 1️⃣ Start Backend

```bash
cd backend/project

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows

# Run server
python manage.py runserver

# Backend now at: http://localhost:8000
```

### 2️⃣ Start React Web App

```bash
# Open new terminal
cd web-app

# Install dependencies (first time only)
npm install

# Start development server
npm run dev

# Web app now at: http://localhost:3000
```

### 3️⃣ Start Flutter Mobile App

```bash
# Open new terminal
cd sparelink

# Install dependencies (first time only)
flutter pub get

# Connect device or start emulator, then:
flutter run

# Or for specific platform:
flutter run -d chrome        # Web browser
flutter run -d macos         # macOS
flutter run -d <device-id>   # Physical device
```

---

## 🔧 Essential Configuration

### Web App Environment Variables

Create `web-app/.env`:
```bash
VITE_API_BASE_URL=http://localhost:8000/api
VITE_GOOGLE_CLIENT_ID=YOUR_GOOGLE_CLIENT_ID
VITE_STRIPE_PUBLISHABLE_KEY=YOUR_STRIPE_KEY
VITE_GOOGLE_MAPS_API_KEY=YOUR_MAPS_KEY
```

### Flutter Configuration

Edit `sparelink/lib/core/constants/api_constants.dart`:
```dart
static const String baseUrl = 'http://localhost:8000/api';  // For iOS simulator
// or
static const String baseUrl = 'http://10.0.2.2:8000/api';   // For Android emulator
```

---

## 🧪 Test the Apps

### Web App:
1. Open http://localhost:3000
2. Click "Login" or "Sign Up"
3. Create an account
4. Browse the homepage
5. View products
6. Add items to cart

### Mobile App:
1. App opens to login screen
2. Click "Register"
3. Fill in details and select user type
4. Login with your credentials
5. See home screen with map and products

---

## 🐛 Common Issues & Fixes

### Backend not starting?
```bash
# Check if port 8000 is in use
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# If something is using it, kill it or use different port
python manage.py runserver 8001
# Then update frontend API URLs
```

### Flutter: Cannot connect to backend?
```bash
# iOS Simulator: use http://localhost:8000
# Android Emulator: use http://10.0.2.2:8000
# Physical Device: use your computer's IP
# Find IP:
ifconfig | grep inet  # macOS/Linux
ipconfig  # Windows
```

### Web App: Module not found?
```bash
cd web-app
rm -rf node_modules package-lock.json
npm install
```

### Flutter: Package not found?
```bash
cd sparelink
flutter clean
flutter pub get
```

### CORS errors in web app?
Backend already configured for CORS. If issues persist:
1. Check `backend/project/project/settings.py`
2. Ensure `CORS_ALLOWED_ORIGINS` includes `http://localhost:3000`
3. Restart backend server

---

## 📱 Testing Different User Types

### Customer Account
```
Email: customer@test.com
Password: testpass123
Type: Customer
```

### Merchant Account
```
Email: merchant@test.com  
Password: testpass123
Type: Merchant
```

### Mechanic Account
```
Email: mechanic@test.com
Password: testpass123
Type: Mechanic
```

*Note: Create these accounts first through registration*

---

## 🗺️ Using Google Maps Features

### Get API Key:
1. Go to: https://console.cloud.google.com
2. Create project
3. Enable Maps SDK for iOS, Android, JavaScript
4. Create API key
5. Add to environment variables

### Add to Web:
```bash
# web-app/.env
VITE_GOOGLE_MAPS_API_KEY=your_key_here
```

### Add to Flutter:

**iOS** - `ios/Runner/AppDelegate.swift`:
```swift
GMSServices.provideAPIKey("YOUR_API_KEY")
```

**Android** - `android/app/src/main/AndroidManifest.xml`:
```xml
<meta-data
    android:name="com.google.android.geo.API_KEY"
    android:value="YOUR_API_KEY"/>
```

---

## 💳 Testing Payments

### Stripe Test Mode:
1. Go to: https://dashboard.stripe.com/test/apikeys
2. Copy publishable key (starts with `pk_test_`)
3. Add to environment variables
4. Use test cards:
   - Success: `4242 4242 4242 4242`
   - Decline: `4000 0000 0000 0002`
   - Any future expiry, any CVC

---

## 📲 Setting Up Google Sign-In

### Get OAuth Credentials:
1. Go to: https://console.cloud.google.com/apis/credentials
2. Create OAuth 2.0 Client ID
3. For Web: Add `http://localhost:3000` to authorized origins
4. For iOS: Add bundle ID
5. For Android: Add SHA-1 fingerprint

### Add to Web:
```bash
# web-app/.env
VITE_GOOGLE_CLIENT_ID=your_client_id.apps.googleusercontent.com
```

### Add to Flutter:

**iOS** - `ios/Runner/Info.plist`:
```xml
<key>CFBundleURLTypes</key>
<array>
    <dict>
        <key>CFBundleURLSchemes</key>
        <array>
            <string>com.googleusercontent.apps.YOUR_CLIENT_ID</string>
        </array>
    </dict>
</array>
```

**Android** - No extra config needed, package name auto-detected

---

## 🎯 Quick Commands Reference

### Backend:
```bash
python manage.py runserver          # Start server
python manage.py createsuperuser    # Create admin
python manage.py makemigrations     # Create migrations
python manage.py migrate            # Apply migrations
```

### Web App:
```bash
npm run dev         # Development server
npm run build       # Production build
npm run preview     # Preview production build
```

### Flutter:
```bash
flutter run                    # Run app
flutter build apk             # Build Android
flutter build ios             # Build iOS
flutter clean                 # Clean build
flutter pub get              # Get dependencies
flutter doctor               # Check setup
```

---

## 📊 Viewing Backend Admin

1. Create superuser:
```bash
cd backend/project
python manage.py createsuperuser
```

2. Open: http://localhost:8000/admin
3. Login with superuser credentials
4. Manage:
   - Users
   - Products
   - Orders
   - Verification records
   - And more...

---

## 🔍 Debugging Tips

### Check Backend Logs:
```bash
# Terminal running backend shows all requests
# Watch for errors in red
```

### Check Web App Console:
```bash
# Open browser DevTools (F12)
# Check Console tab for errors
# Check Network tab for failed requests
```

### Check Flutter Logs:
```bash
# Terminal running flutter shows all logs
flutter logs  # For more detailed logs
```

### Test API Directly:
```bash
# Using curl
curl http://localhost:8000/api/products/

# Or use Postman/Insomnia
```

---

## 🎓 Next Steps After Setup

1. ✅ Verify all servers are running
2. ✅ Create a test account
3. ✅ Browse products (seed some data in admin)
4. ✅ Test authentication
5. ✅ Check home screen loads
6. 📝 Start building remaining screens
7. 🔑 Add API keys for full functionality
8. 🧪 Test payment flow
9. 🚀 Deploy to staging

---

## 📞 Need Help?

**Check Documentation:**
- `FRONTEND_README.md` - Complete frontend guide
- `IMPLEMENTATION_STATUS.md` - What's built
- `backend/project/CARSPHERE_DOCUMENTATION.md` - Backend docs

**Common Resources:**
- Flutter docs: https://flutter.dev/docs
- React docs: https://react.dev
- Vite docs: https://vitejs.dev
- Django docs: https://docs.djangoproject.com

---

## ✅ Checklist: Ready to Code?

- [ ] Backend running on port 8000
- [ ] Web app running on port 3000
- [ ] Flutter app can connect to backend
- [ ] Can register a new user
- [ ] Can login successfully
- [ ] Home page loads
- [ ] Environment variables configured
- [ ] Database has some test data

**If all checked:** 🎉 You're ready to start building features!

---

**Last Updated:** December 2024  
**Quick Start Version:** 1.0
