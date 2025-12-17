import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config

    // If 401 and not already retried
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true

      try {
        const refreshToken = localStorage.getItem('refresh_token')
        if (!refreshToken) {
          throw new Error('No refresh token')
        }

        const response = await axios.post(`${API_BASE_URL}/auth/token/refresh/`, {
          refresh: refreshToken,
        })

        const { access } = response.data
        localStorage.setItem('access_token', access)

        // Retry original request with new token
        originalRequest.headers.Authorization = `Bearer ${access}`
        return api(originalRequest)
      } catch (err) {
        // Refresh failed, logout user
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        localStorage.removeItem('user')
        window.location.href = '/login'
        return Promise.reject(err)
      }
    }

    return Promise.reject(error)
  }
)

// Auth APIs
export const authAPI = {
  register: (data) => api.post('/auth/register/', data),
  login: (email, password) => api.post('/auth/login/', { email, password }),
  googleLogin: (idToken) => api.post('/auth/google/', { id_token: idToken }),
  logout: () => api.post('/auth/logout/'),
  getProfile: () => api.get('/auth/profile/'),
  updateProfile: (data) => api.patch('/auth/profile/', data),
}

// Products APIs
export const productsAPI = {
  getAll: (params) => api.get('/products/', { params }),
  getById: (id) => api.get(`/products/${id}/`),
  search: (query) => api.get('/products/', { params: { search: query } }),
  getCategories: () => api.get('/products/categories/'),
}

// Cart APIs
export const cartAPI = {
  get: () => api.get('/cart/'),
  add: (productId, quantity) => api.post('/cart/items/', { product_id: productId, quantity }),
  update: (itemId, quantity) => api.patch(`/cart/items/${itemId}/`, { quantity }),
  remove: (itemId) => api.delete(`/cart/items/${itemId}/`),
  clear: () => api.delete('/cart/clear/'),
}

// Orders APIs
export const ordersAPI = {
  create: (data) => api.post('/orders/', data),
  getAll: (params) => api.get('/orders/', { params }),
  getById: (id) => api.get(`/orders/${id}/`),
  track: (id) => api.get(`/orders/${id}/tracking/`),
  cancel: (id) => api.post(`/orders/${id}/cancel/`),
}

// Payments APIs
export const paymentsAPI = {
  initiate: (orderId, paymentMethod) =>
    api.post('/payments/initiate/', { order_id: orderId, payment_method: paymentMethod }),
  verify: (transactionRef) => api.post('/payments/verify/', { transaction_ref: transactionRef }),
  createStripeIntent: (orderId) => api.post('/payments/stripe/create-intent/', { order_id: orderId }),
}

// Mechanics APIs
export const mechanicsAPI = {
  getAll: (params) => api.get('/mechanics/', { params }),
  getById: (id) => api.get(`/mechanics/${id}/`),
  getNearby: (lat, lng, radius = 5) =>
    api.get('/mechanics/', { params: { lat, lng, radius } }),
  requestService: (data) => api.post('/mechanics/service-request/', data),
}

// AI Verification APIs
export const verificationAPI = {
  submit: (data) => api.post('/ai-verification/', data),
  getStatus: (id) => api.get(`/ai-verification/${id}/`),
}

// Subscriptions APIs
export const subscriptionsAPI = {
  getPlans: () => api.get('/subscriptions/plans/'),
  subscribe: (planId, paymentMethod) =>
    api.post('/subscriptions/', { plan_id: planId, payment_method: paymentMethod }),
  getCurrent: () => api.get('/subscriptions/current/'),
  cancel: (id) => api.post(`/subscriptions/${id}/cancel/`),
}

// Chat/Messages APIs
export const chatAPI = {
  getConversations: () => api.get('/chat/conversations/'),
  getMessages: (conversationId) => api.get(`/chat/conversations/${conversationId}/messages/`),
  sendMessage: (conversationId, message) =>
    api.post(`/chat/conversations/${conversationId}/messages/`, { message }),
}

// Notifications APIs
export const notificationsAPI = {
  getAll: () => api.get('/notifications/'),
  markRead: (id) => api.post(`/notifications/${id}/read/`),
  markAllRead: () => api.post('/notifications/mark-all-read/'),
}

export default api
