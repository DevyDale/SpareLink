import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './stores/authStore'

// Layouts
import MainLayout from './layouts/MainLayout'
import AuthLayout from './layouts/AuthLayout'

// Pages
import HomePage from './pages/Home'
import LoginPage from './pages/auth/Login'
import RegisterPage from './pages/auth/Register'
import ProductsPage from './pages/products/Products'
import ProductDetailPage from './pages/products/ProductDetail'
import CartPage from './pages/cart/Cart'
import CheckoutPage from './pages/checkout/Checkout'
import OrdersPage from './pages/orders/Orders'
import OrderDetailPage from './pages/orders/OrderDetail'
import MechanicsPage from './pages/mechanics/Mechanics'
import ChatPage from './pages/chat/Chat'
import ProfilePage from './pages/profile/Profile'
import NotificationsPage from './pages/notifications/Notifications'

function App() {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated)

  return (
    <Routes>
      {/* Public Routes */}
      <Route element={<AuthLayout />}>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
      </Route>

      {/* Protected Routes */}
      <Route element={<MainLayout />}>
        <Route path="/" element={<HomePage />} />
        <Route path="/products" element={<ProductsPage />} />
        <Route path="/products/:id" element={<ProductDetailPage />} />
        <Route path="/mechanics" element={<MechanicsPage />} />
        
        {/* Auth Required */}
        <Route
          path="/cart"
          element={isAuthenticated ? <CartPage /> : <Navigate to="/login" />}
        />
        <Route
          path="/checkout"
          element={isAuthenticated ? <CheckoutPage /> : <Navigate to="/login" />}
        />
        <Route
          path="/orders"
          element={isAuthenticated ? <OrdersPage /> : <Navigate to="/login" />}
        />
        <Route
          path="/orders/:id"
          element={isAuthenticated ? <OrderDetailPage /> : <Navigate to="/login" />}
        />
        <Route
          path="/chat"
          element={isAuthenticated ? <ChatPage /> : <Navigate to="/login" />}
        />
        <Route
          path="/profile"
          element={isAuthenticated ? <ProfilePage /> : <Navigate to="/login" />}
        />
        <Route
          path="/notifications"
          element={isAuthenticated ? <NotificationsPage /> : <Navigate to="/login" />}
        />
      </Route>
    </Routes>
  )
}

export default App
