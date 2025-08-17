import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '../services/api'
import { useContentStore } from './content'
import { useProfileStore } from './profileStore'
import { useProfileAnalysisStore } from './profileAnalysis'
import { useIntegratedWorkflowStore } from './integratedWorkflowStore'
import { useFollowersStore } from './followersStore'

export const useAuthStore = defineStore('auth', () => {
  // State
  const user = ref(null)
  const isAuthenticated = ref(false)
  const error = ref(null)
  const loading = ref(false)

  // Getters
  const credits = computed(() => user.value?.credits || 0)
  const username = computed(() => user.value?.username || '')

  // Actions
  async function register(userData) {
    try {
      loading.value = true
      error.value = null
      const response = await api.register(userData)

      if (response.success) {
        user.value = response.user
        isAuthenticated.value = true

        // Clear all stores
        const contentStore = useContentStore()
        const profileStore = useProfileStore()
        const profileAnalysisStore = useProfileAnalysisStore()
        const integratedWorkflowStore = useIntegratedWorkflowStore()
        const followersStore = useFollowersStore()

        contentStore.clearAllContent()
        profileStore.clearState()
        profileAnalysisStore.clearState()
        integratedWorkflowStore.clearState()
        followersStore.reset()

        // Save user ID to chrome.storage.local for browser extension
        if (window.chrome && window.chrome.storage) {
          try {
            window.chrome.storage.local.set({ userId: user.value.id, username: user.value.username })
          } catch (e) {
            console.error('Failed to store user data in chrome.storage:', e)
          }
        }

        return { success: true }
      } else {
        error.value = response.error || 'Registration failed'
        return { success: false, error: error.value }
      }
    } catch (err) {
      error.value = err.message || 'Registration failed'
      return { success: false, error: error.value }
    } finally {
      loading.value = false
    }
  }

  async function login(credentials) {
    try {
      loading.value = true
      error.value = null
      const response = await api.login(credentials)

      if (response.success) {
        user.value = response.user
        isAuthenticated.value = true

        // Clear all stores
        const contentStore = useContentStore()
        const profileStore = useProfileStore()
        const profileAnalysisStore = useProfileAnalysisStore()
        const integratedWorkflowStore = useIntegratedWorkflowStore()
        const followersStore = useFollowersStore()

        contentStore.clearAllContent()
        profileStore.clearState()
        profileAnalysisStore.clearState()
        integratedWorkflowStore.clearState()
        followersStore.reset()

        // Save user ID to chrome.storage.local for browser extension
        if (window.chrome && window.chrome.storage) {
          try {
            window.chrome.storage.local.set({ userId: user.value.id, username: user.value.username })
          } catch (e) {
            console.error('Failed to store user data in chrome.storage:', e)
          }
        }

        return { success: true }
      } else {
        error.value = response.error || 'Login failed'
        return { success: false, error: error.value }
      }
    } catch (err) {
      error.value = err.message || 'Login failed'
      return { success: false, error: error.value }
    } finally {
      loading.value = false
    }
  }

  async function logout() {
    try {
      loading.value = true
      const response = await api.logout()

      if (response.success) {
        // Clear user's content before logout
        const contentStore = useContentStore()
        contentStore.clearAllContent()

        user.value = null
        isAuthenticated.value = false

        // Clear user data from chrome.storage.local
        if (window.chrome && window.chrome.storage) {
          try {
            window.chrome.storage.local.remove(['userId', 'username'])
          } catch (e) {
            console.error('Failed to remove user data from chrome.storage:', e)
          }
        }

        return { success: true }
      } else {
        error.value = response.error || 'Logout failed'
        return { success: false, error: error.value }
      }
    } catch (err) {
      error.value = err.message || 'Logout failed'
      return { success: false, error: error.value }
    } finally {
      loading.value = false
    }
  }

  async function checkAuth() {
    try {
      loading.value = true
      const response = await api.getUser()

      if (response.success) {
        user.value = response.user
        isAuthenticated.value = true
        return true
      } else {
        user.value = null
        isAuthenticated.value = false
        return false
      }
    } catch (error) {
      console.error('Auth check failed:', error)
      user.value = null
      isAuthenticated.value = false
      return false
    } finally {
      loading.value = false
    }
  }

  async function fetchCredits() {
    try {
      const response = await api.getCredits()

      if (response.success && user.value) {
        user.value.credits = response.credits
        return response.credits
      }
      return 0
    } catch (err) {
      console.error('Error fetching credits:', err)
      return 0
    }
  }

  return {
    user,
    isAuthenticated,
    error,
    loading,
    credits,
    username,
    register,
    login,
    logout,
    checkAuth,
    fetchCredits
  }
})
