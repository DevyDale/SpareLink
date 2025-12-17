import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { authAPI } from '../services/api'
import toast from 'react-hot-toast'

export const useAuthStore = create(
  persist(
    (set, get) => ({
      user: null,
      isAuthenticated: false,
      isLoading: false,

      login: async (email, password) => {
        set({ isLoading: true })
        try {
          const response = await authAPI.login(email, password)
          const { access, refresh, user } = response.data

          localStorage.setItem('access_token', access)
          localStorage.setItem('refresh_token', refresh)

          set({
            user,
            isAuthenticated: true,
            isLoading: false,
          })

          toast.success('Login successful!')
          return response.data
        } catch (error) {
          set({ isLoading: false })
          const message = error.response?.data?.detail || 'Login failed'
          toast.error(message)
          throw error
        }
      },

      register: async (data) => {
        set({ isLoading: true })
        try {
          const response = await authAPI.register(data)
          const { access, refresh, user } = response.data

          localStorage.setItem('access_token', access)
          localStorage.setItem('refresh_token', refresh)

          set({
            user,
            isAuthenticated: true,
            isLoading: false,
          })

          toast.success('Registration successful!')
          return response.data
        } catch (error) {
          set({ isLoading: false })
          const message = error.response?.data?.email?.[0] || error.response?.data?.detail || 'Registration failed'
          toast.error(message)
          throw error
        }
      },

      googleLogin: async (credential) => {
        set({ isLoading: true })
        try {
          const response = await authAPI.googleLogin(credential)
          const { access, refresh, user } = response.data

          localStorage.setItem('access_token', access)
          localStorage.setItem('refresh_token', refresh)

          set({
            user,
            isAuthenticated: true,
            isLoading: false,
          })

          toast.success('Google login successful!')
          return response.data
        } catch (error) {
          set({ isLoading: false })
          const message = error.response?.data?.detail || 'Google login failed'
          toast.error(message)
          throw error
        }
      },

      logout: async () => {
        try {
          await authAPI.logout()
        } catch (error) {
          console.error('Logout error:', error)
        }

        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        
        set({
          user: null,
          isAuthenticated: false,
        })

        toast.success('Logged out successfully')
      },

      updateProfile: async (data) => {
        try {
          const response = await authAPI.updateProfile(data)
          set({ user: response.data })
          toast.success('Profile updated successfully')
          return response.data
        } catch (error) {
          const message = error.response?.data?.detail || 'Profile update failed'
          toast.error(message)
          throw error
        }
      },

      initializeAuth: async () => {
        const token = localStorage.getItem('access_token')
        if (!token) {
          set({ isAuthenticated: false, user: null })
          return
        }

        try {
          const response = await authAPI.getProfile()
          set({
            user: response.data,
            isAuthenticated: true,
          })
        } catch (error) {
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
          set({
            user: null,
            isAuthenticated: false,
          })
        }
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
)
