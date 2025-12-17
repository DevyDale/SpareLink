# 📱 CARSPHERE Flutter Integration Guide

## Overview
This guide shows you how to integrate your Flutter app with the CARSPHERE backend.

---

## 📦 Required Packages

Add to `pubspec.yaml`:

```yaml
dependencies:
  flutter:
    sdk: flutter
  
  # HTTP & API
  http: ^1.1.0
  dio: ^5.4.0
  
  # Google Sign-In
  google_sign_in: ^6.1.6
  
  # Maps & Location
  google_maps_flutter: ^2.5.0
  geolocator: ^10.1.0
  geocoding: ^2.1.1
  
  # Real-time Communication
  web_socket_channel: ^2.4.0
  socket_io_client: ^2.0.3
  
  # Payment
  flutter_stripe: ^10.1.0
  
  # Push Notifications
  onesignal_flutter: ^5.0.0
  
  # State Management
  provider: ^6.1.1
  
  # Storage
  shared_preferences: ^2.2.2
  flutter_secure_storage: ^9.0.0
  
  # Image Handling
  image_picker: ^1.0.4
  cached_network_image: ^3.3.0
  
  # UI Components
  flutter_rating_bar: ^4.0.1
  shimmer: ^3.0.0
  lottie: ^2.7.0
```

---

## 🔐 Google Sign-In Implementation

### 1. Configure Android

`android/app/src/main/AndroidManifest.xml`:
```xml
<application>
    <!-- Add this -->
    <meta-data
        android:name="com.google.android.gms.wallet.api.enabled"
        android:value="true" />
</application>
```

`android/app/build.gradle`:
```gradle
dependencies {
    implementation 'com.google.android.gms:play-services-auth:20.7.0'
}
```

### 2. Configure iOS

`ios/Runner/Info.plist`:
```xml
<key>CFBundleURLTypes</key>
<array>
    <dict>
        <key>CFBundleTypeRole</key>
        <string>Editor</string>
        <key>CFBundleURLSchemes</key>
        <array>
            <string>com.googleusercontent.apps.YOUR-CLIENT-ID</string>
        </array>
    </dict>
</array>
```

### 3. Google Sign-In Service

`lib/services/auth_service.dart`:
```dart
import 'package:google_sign_in/google_sign_in.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';

class AuthService {
  static const String baseUrl = 'https://api.carsphere.com';
  
  final GoogleSignIn _googleSignIn = GoogleSignIn(
    scopes: ['email', 'profile'],
  );
  
  // Google Sign-In
  Future<Map<String, dynamic>?> signInWithGoogle({String role = 'customer'}) async {
    try {
      // Trigger Google Sign-In flow
      final GoogleSignInAccount? googleUser = await _googleSignIn.signIn();
      
      if (googleUser == null) {
        return null; // User cancelled
      }
      
      // Get authentication details
      final GoogleSignInAuthentication googleAuth = 
          await googleUser.authentication;
      
      // Send ID token to backend
      final response = await http.post(
        Uri.parse('$baseUrl/api/auth/google/'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({
          'token': googleAuth.idToken,
          'role': role,
        }),
      );
      
      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        
        // Save tokens
        await _saveTokens(
          data['access'],
          data['refresh'],
        );
        
        return data;
      } else {
        throw Exception('Failed to sign in');
      }
    } catch (e) {
      print('Error signing in with Google: $e');
      return null;
    }
  }
  
  // Email/Password Sign-In
  Future<Map<String, dynamic>?> signInWithEmail(
    String email,
    String password,
  ) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/api/auth/token/'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({
          'username': email,
          'password': password,
        }),
      );
      
      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        await _saveTokens(data['access'], data['refresh']);
        return data;
      }
      return null;
    } catch (e) {
      print('Error signing in: $e');
      return null;
    }
  }
  
  // Sign Out
  Future<void> signOut() async {
    await _googleSignIn.signOut();
    await _clearTokens();
  }
  
  // Save tokens
  Future<void> _saveTokens(String access, String refresh) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('access_token', access);
    await prefs.setString('refresh_token', refresh);
  }
  
  // Clear tokens
  Future<void> _clearTokens() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('access_token');
    await prefs.remove('refresh_token');
  }
  
  // Get access token
  Future<String?> getAccessToken() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString('access_token');
  }
}
```

---

## 🌐 API Service

`lib/services/api_service.dart`:
```dart
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'auth_service.dart';

class ApiService {
  static const String baseUrl = 'https://api.carsphere.com';
  final AuthService _authService = AuthService();
  
  // GET request
  Future<dynamic> get(String endpoint) async {
    final token = await _authService.getAccessToken();
    
    final response = await http.get(
      Uri.parse('$baseUrl$endpoint'),
      headers: {
        'Content-Type': 'application/json',
        if (token != null) 'Authorization': 'Bearer $token',
      },
    );
    
    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw Exception('Failed to load data');
    }
  }
  
  // POST request
  Future<dynamic> post(String endpoint, Map<String, dynamic> data) async {
    final token = await _authService.getAccessToken();
    
    final response = await http.post(
      Uri.parse('$baseUrl$endpoint'),
      headers: {
        'Content-Type': 'application/json',
        if (token != null) 'Authorization': 'Bearer $token',
      },
      body: json.encode(data),
    );
    
    if (response.statusCode == 200 || response.statusCode == 201) {
      return json.decode(response.body);
    } else {
      throw Exception('Failed to post data');
    }
  }
  
  // Example: Get products
  Future<List<dynamic>> getProducts() async {
    return await get('/api/products/');
  }
  
  // Example: Create order
  Future<dynamic> createOrder(Map<String, dynamic> orderData) async {
    return await post('/api/orders/', orderData);
  }
}
```

---

## 🗺️ Google Maps Integration

`lib/screens/map_screen.dart`:
```dart
import 'package:flutter/material.dart';
import 'package:google_maps_flutter/google_maps_flutter.dart';
import 'package:geolocator/geolocator.dart';

class MapScreen extends StatefulWidget {
  @override
  _MapScreenState createState() => _MapScreenState();
}

class _MapScreenState extends State<MapScreen> {
  GoogleMapController? _mapController;
  Position? _currentPosition;
  Set<Marker> _markers = {};
  
  @override
  void initState() {
    super.initState();
    _getCurrentLocation();
  }
  
  Future<void> _getCurrentLocation() async {
    // Check permissions
    LocationPermission permission = await Geolocator.checkPermission();
    
    if (permission == LocationPermission.denied) {
      permission = await Geolocator.requestPermission();
    }
    
    if (permission == LocationPermission.deniedForever) {
      return;
    }
    
    // Get current position
    Position position = await Geolocator.getCurrentPosition(
      desiredAccuracy: LocationAccuracy.high,
    );
    
    setState(() {
      _currentPosition = position;
      
      // Add marker for current location
      _markers.add(
        Marker(
          markerId: MarkerId('current_location'),
          position: LatLng(position.latitude, position.longitude),
          infoWindow: InfoWindow(title: 'You are here'),
        ),
      );
    });
    
    // Move camera to current location
    _mapController?.animateCamera(
      CameraUpdate.newLatLng(
        LatLng(position.latitude, position.longitude),
      ),
    );
  }
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Map')),
      body: _currentPosition == null
          ? Center(child: CircularProgressIndicator())
          : GoogleMap(
              initialCameraPosition: CameraPosition(
                target: LatLng(
                  _currentPosition!.latitude,
                  _currentPosition!.longitude,
                ),
                zoom: 15,
              ),
              onMapCreated: (controller) {
                _mapController = controller;
              },
              markers: _markers,
              myLocationEnabled: true,
              myLocationButtonEnabled: true,
            ),
    );
  }
}
```

---

## 💳 Stripe Payment Integration

### 1. Configure Stripe

`lib/services/payment_service.dart`:
```dart
import 'package:flutter_stripe/flutter_stripe.dart';
import 'api_service.dart';

class PaymentService {
  final ApiService _apiService = ApiService();
  
  // Initialize Stripe
  static Future<void> init() async {
    Stripe.publishableKey = 'pk_test_YOUR_PUBLISHABLE_KEY';
    await Stripe.instance.applySettings();
  }
  
  // Create payment
  Future<bool> createPayment(double amount) async {
    try {
      // 1. Create payment intent on backend
      final response = await _apiService.post(
        '/api/payments/stripe/create/',
        {'amount': amount, 'currency': 'usd'},
      );
      
      final clientSecret = response['client_secret'];
      
      // 2. Initialize payment sheet
      await Stripe.instance.initPaymentSheet(
        paymentSheetParameters: SetupPaymentSheetParameters(
          merchantDisplayName: 'CARSPHERE',
          paymentIntentClientSecret: clientSecret,
          style: ThemeMode.system,
        ),
      );
      
      // 3. Display payment sheet
      await Stripe.instance.presentPaymentSheet();
      
      return true;
    } catch (e) {
      print('Error processing payment: $e');
      return false;
    }
  }
}
```

---

## 🔔 Push Notifications

`lib/services/notification_service.dart`:
```dart
import 'package:onesignal_flutter/onesignal_flutter.dart';

class NotificationService {
  static Future<void> init() async {
    // Initialize OneSignal
    OneSignal.initialize('YOUR_ONESIGNAL_APP_ID');
    
    // Request permission
    await OneSignal.Notifications.requestPermission(true);
    
    // Handle notification opened
    OneSignal.Notifications.addClickListener((event) {
      print('Notification clicked: ${event.notification.body}');
      // Handle navigation
    });
  }
  
  // Get device ID
  static Future<String?> getDeviceId() async {
    final deviceState = OneSignal.User.pushSubscription.id;
    return deviceState;
  }
}
```

---

## 💬 Real-Time Chat (WebSocket)

`lib/services/chat_service.dart`:
```dart
import 'package:web_socket_channel/web_socket_channel.dart';
import 'dart:convert';

class ChatService {
  WebSocketChannel? _channel;
  
  void connect(String conversationId, String token) {
    _channel = WebSocketChannel.connect(
      Uri.parse('wss://api.carsphere.com/ws/chat/$conversationId/?token=$token'),
    );
  }
  
  void sendMessage(String message) {
    _channel?.sink.add(json.encode({
      'message': message,
      'type': 'chat_message',
    }));
  }
  
  Stream<dynamic> get messages {
    return _channel!.stream.map((data) => json.decode(data));
  }
  
  void disconnect() {
    _channel?.sink.close();
  }
}
```

---

## 📱 Main App Structure

`lib/main.dart`:
```dart
import 'package:flutter/material.dart';
import 'services/payment_service.dart';
import 'services/notification_service.dart';
import 'screens/splash_screen.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  
  // Initialize services
  await PaymentService.init();
  await NotificationService.init();
  
  runApp(MyApp());
}

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'CARSPHERE',
      theme: ThemeData(
        primarySwatch: Colors.blue,
        visualDensity: VisualDensity.adaptivePlatformDensity,
      ),
      home: SplashScreen(),
    );
  }
}
```

---

## 🎨 Sample Login Screen

`lib/screens/login_screen.dart`:
```dart
import 'package:flutter/material.dart';
import '../services/auth_service.dart';

class LoginScreen extends StatefulWidget {
  @override
  _LoginScreenState createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final AuthService _authService = AuthService();
  bool _isLoading = false;
  
  Future<void> _handleGoogleSignIn() async {
    setState(() => _isLoading = true);
    
    try {
      final result = await _authService.signInWithGoogle();
      
      if (result != null) {
        // Navigate to home screen
        Navigator.pushReplacementNamed(context, '/home');
      }
    } finally {
      setState(() => _isLoading = false);
    }
  }
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: _isLoading
            ? CircularProgressIndicator()
            : Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  // Logo
                  FlutterLogo(size: 100),
                  SizedBox(height: 40),
                  
                  // Google Sign-In Button
                  ElevatedButton.icon(
                    onPressed: _handleGoogleSignIn,
                    icon: Icon(Icons.login),
                    label: Text('Sign in with Google'),
                    style: ElevatedButton.styleFrom(
                      padding: EdgeInsets.symmetric(
                        horizontal: 30,
                        vertical: 15,
                      ),
                    ),
                  ),
                ],
              ),
      ),
    );
  }
}
```

---

## 📋 Complete Integration Checklist

- [ ] Install all required packages
- [ ] Configure Google Sign-In (Android & iOS)
- [ ] Set up API service with authentication
- [ ] Implement Google Maps
- [ ] Configure Stripe payments
- [ ] Set up OneSignal push notifications
- [ ] Implement WebSocket chat
- [ ] Create product listing screens
- [ ] Create order flow
- [ ] Add GPS tracking for deliveries
- [ ] Test on iOS
- [ ] Test on Android
- [ ] Handle network errors
- [ ] Add loading states
- [ ] Implement offline support
- [ ] Add analytics

---

**Your Flutter app is now ready to connect with CARSPHERE! 🚀**
