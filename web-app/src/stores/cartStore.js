import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { cartAPI } from '../services/api'
import toast from 'react-hot-toast'

export const useCartStore = create(
  persist(
    (set, get) => ({
      cart: null,
      items: [],
      total: 0,
      isLoading: false,

      fetchCart: async () => {
        set({ isLoading: true })
        try {
          const response = await cartAPI.get()
          set({
            cart: response.data,
            items: response.data.items || [],
            total: response.data.total || 0,
            isLoading: false,
          })
        } catch (error) {
          set({ isLoading: false })
          console.error('Error fetching cart:', error)
        }
      },

      addItem: async (productId, quantity = 1) => {
        try {
          const response = await cartAPI.add(productId, quantity)
          set({
            cart: response.data,
            items: response.data.items || [],
            total: response.data.total || 0,
          })
          toast.success('Item added to cart')
        } catch (error) {
          const message = error.response?.data?.detail || 'Failed to add item to cart'
          toast.error(message)
          throw error
        }
      },

      updateItem: async (itemId, quantity) => {
        try {
          const response = await cartAPI.update(itemId, quantity)
          set({
            cart: response.data,
            items: response.data.items || [],
            total: response.data.total || 0,
          })
          toast.success('Cart updated')
        } catch (error) {
          const message = error.response?.data?.detail || 'Failed to update cart'
          toast.error(message)
          throw error
        }
      },

      removeItem: async (itemId) => {
        try {
          await cartAPI.remove(itemId)
          const newItems = get().items.filter((item) => item.id !== itemId)
          const newTotal = newItems.reduce((sum, item) => sum + (item.price * item.quantity), 0)
          set({
            items: newItems,
            total: newTotal,
          })
          toast.success('Item removed from cart')
        } catch (error) {
          const message = error.response?.data?.detail || 'Failed to remove item'
          toast.error(message)
          throw error
        }
      },

      clearCart: async () => {
        try {
          await cartAPI.clear()
          set({
            cart: null,
            items: [],
            total: 0,
          })
          toast.success('Cart cleared')
        } catch (error) {
          const message = error.response?.data?.detail || 'Failed to clear cart'
          toast.error(message)
          throw error
        }
      },

      getItemCount: () => {
        return get().items.reduce((count, item) => count + item.quantity, 0)
      },
    }),
    {
      name: 'cart-storage',
      partialize: (state) => ({
        items: state.items,
        total: state.total,
      }),
    }
  )
)
