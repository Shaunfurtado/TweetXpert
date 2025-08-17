import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useContentStore } from './content'

export const useFollowersStore = defineStore('followers', () => {
  // State
  const isExtensionActive = ref(false)
  const isValidFollowersPage = ref(false)
  const currentUrl = ref('')
  const isExtracting = ref(false)
  const hasStopped = ref(false)
  const isSaving = ref(false)
  const extractedFollowers = ref([])
  const extractionProgress = ref(0)
  const extractionError = ref(null)
  const targetUsername = ref('')
  const followerType = ref('')

  // Computed properties
  const canExtract = computed(() =>
    isExtensionActive.value &&
    isValidFollowersPage.value &&
    !isExtracting.value
  )

  const hasResults = computed(() => extractedFollowers.value.length > 0)
  const followerCount = computed(() => extractionProgress.value)
  const error = computed(() => extractionError.value)

  // Check if extension is installed and active
  const checkExtension = async () => {
    try {
      await getCurrentTabUrl()

      if (typeof chrome === 'undefined' || !chrome.runtime) {
        isExtensionActive.value = false
        isValidFollowersPage.value = false
        return false
      }

      isExtensionActive.value = true
      isValidFollowersPage.value = checkIfValidFollowersPage()

      // Validate the followers page through the content script
      try {
        const tabs = await chrome.tabs.query({ active: true, currentWindow: true })
        if (tabs && tabs.length > 0) {
          const validateResponse = await chrome.tabs.sendMessage(tabs[0].id, {
            action: 'validateFollowersPage'
          })

          isValidFollowersPage.value = validateResponse?.isValid || checkIfValidFollowersPage()
        }
      } catch (validationError) {
        console.warn('Followers page validation error:', validationError)
        isValidFollowersPage.value = checkIfValidFollowersPage()
      }

      return isExtensionActive.value
    } catch (error) {
      console.error('Extension check failed:', error)
      isExtensionActive.value = false
      isValidFollowersPage.value = false
      return false
    }
  }

  // Get the current tab URL
  const getCurrentTabUrl = async () => {
    if (typeof chrome === 'undefined' || !chrome.tabs) {
      return
    }

    try {
      const tabs = await chrome.tabs.query({ active: true, currentWindow: true })
      if (tabs && tabs.length > 0) {
        currentUrl.value = tabs[0].url
      }
    } catch (error) {
      console.error('Error getting current tab URL:', error)
    }
  }

  // Update URL and check if it's a valid followers page
  const updateUrl = (url) => {
    if (url) {
      currentUrl.value = url
    } else {
      getCurrentTabUrl()
    }
    checkExtension()
  }

  // Check if current page is a valid followers/following page
  const checkIfValidFollowersPage = () => {
    try {
      const url = new URL(currentUrl.value)
      const hostname = url.hostname
      const pathname = url.pathname

      if (!(hostname === 'x.com' || hostname === 'twitter.com' || hostname.endsWith('twitter.com'))) {
        return false
      }

      const userFollowersRegex = /^\/([a-zA-Z0-9_]+)\/(followers|followers_you_follow|verified_followers|following)\/?$/
      const match = pathname.match(userFollowersRegex)

      if (match) {
        const username = match[1]
        const pageType = match[2]

        if (['home', 'explore', 'notifications', 'messages', 'settings'].includes(username)) {
          return false
        }

        targetUsername.value = username
        followerType.value = pageType
        return true
      }

      return false
    } catch (error) {
      console.error('Error checking page validity:', error)
      return false
    }
  }

  // Start the extraction process
  const extractFollowers = async () => {
    if (!canExtract.value) return false

    try {
      // Reset state
      isExtracting.value = true
      extractionProgress.value = 0
      extractionError.value = null

      const tabs = await chrome.tabs.query({ active: true, currentWindow: true })
      if (!tabs || !tabs.length) {
        throw new Error('No active tab found')
      }

      // Ensure the followers script is loaded before starting extraction
      const scriptResponse = await chrome.runtime.sendMessage({
        action: 'ensureFollowersScriptLoaded'
      })

      if (!scriptResponse || !scriptResponse.success) {
        throw new Error('Failed to load followers extraction script')
      }

      const response = await chrome.tabs.sendMessage(tabs[0].id, {
        action: 'extractFollowers'
      })

      if (!response || !response.success) {
        extractionError.value = 'Failed to start follower extraction. Please refresh the page and try again.'
        throw new Error('Failed to start extraction: ' + (response?.error || 'Unknown error'))
      }

      // Set up polling to check progress
      const progressInterval = setInterval(async () => {
        try {
          const progressResponse = await chrome.tabs.sendMessage(tabs[0].id, {
            action: 'getFollowersCount'
          })

          if (progressResponse && progressResponse.count) {
            extractionProgress.value = progressResponse.count
          }

          if (!progressResponse.isExtracting) {
            clearInterval(progressInterval)
            const dataResponse = await chrome.tabs.sendMessage(tabs[0].id, {
              action: 'getFollowersData'
            })

            if (dataResponse && dataResponse.success) {
              extractedFollowers.value = dataResponse.profiles
              saveFollowersToLocalStorage()
            }
            isExtracting.value = false
          }
        } catch (error) {
          console.warn('Progress check error:', error)
        }
      }, 1000)

      return true
    } catch (error) {
      console.error('Extraction failed:', error)
      extractionError.value = error.message
      isExtracting.value = false
      return false
    }
  }

  // Stop the extraction process
  const stopExtraction = async () => {
    try {
      isSaving.value = true
      const tabs = await chrome.tabs.query({ active: true, currentWindow: true })
      if (tabs && tabs.length > 0) {
        const response = await chrome.tabs.sendMessage(tabs[0].id, { action: 'stopExtraction' })

        // Handle auto-save response
        if (response && response.autoSaved) {
          if (response.saveResult && response.saveResult.success) {
            // Auto-save was successful
            extractionError.value = null
            // Load the followers data if not already loaded
            if (extractedFollowers.value.length === 0) {
              const dataResponse = await chrome.tabs.sendMessage(tabs[0].id, {
                action: 'getFollowersData'
              })
              if (dataResponse && dataResponse.success) {
                extractedFollowers.value = dataResponse.profiles
                saveFollowersToLocalStorage()
              }
            }
          } else {
            // Auto-save failed
            extractionError.value = response.error || 'Failed to auto-save followers'
          }
        }
      }
      isExtracting.value = false
      hasStopped.value = true
    } catch (error) {
      console.error('Failed to stop extraction:', error)
      extractionError.value = error.message
    } finally {
      isSaving.value = false
    }
  }

  // Save followers data
  const saveFollowers = async () => {
    if (!extractedFollowers.value.length) {
      extractionError.value = 'No followers data to save'
      return { success: false, error: 'No followers data to save' }
    }

    try {
      isSaving.value = true
      const tabs = await chrome.tabs.query({ active: true, currentWindow: true })
      if (!tabs || !tabs.length) throw new Error('No active tab found')

      // Get the current URL for metadata
      const currentTabUrl = tabs[0].url

      // Prepare metadata for saving
      const metadata = {
        url: currentTabUrl,
        username: targetUsername.value,
        timestamp: new Date().toISOString(),
        type: 'followers',
        source: 'twitter',
        count: extractedFollowers.value.length
      }

      // Send message with both action and data
      const response = await chrome.runtime.sendMessage({
        action: 'saveFollowers',
        content: JSON.stringify(extractedFollowers.value, null, 2),
        metadata: metadata
      })

      if (!response || !response.success) {
        throw new Error(response?.error || 'Failed to save followers')
      }

      // Clear any previous errors on successful save
      extractionError.value = null
      return response
    } catch (error) {
      console.error('Save followers error:', error)
      extractionError.value = error.message
      return { success: false, error: error.message }
    } finally {
      isSaving.value = false
    }
  }

  // Save followers to localStorage for persistence
  const saveFollowersToLocalStorage = () => {
    if (!extractedFollowers.value.length) return

    try {
      const key = `twitter_followers_${targetUsername.value}_${followerType.value}`
      localStorage.setItem(key, JSON.stringify({
        followers: extractedFollowers.value,
        timestamp: new Date().toISOString(),
        username: targetUsername.value,
        type: followerType.value,
        count: extractedFollowers.value.length
      }))
    } catch (error) {
      console.error('Failed to save followers to localStorage:', error)
    }
  }

  // Load followers from localStorage
  const loadFollowersFromLocalStorage = () => {
    if (!targetUsername.value || !followerType.value) return

    try {
      const key = `twitter_followers_${targetUsername.value}_${followerType.value}`
      const stored = localStorage.getItem(key)

      if (stored) {
        const data = JSON.parse(stored)
        if (data.followers && Array.isArray(data.followers)) {
          extractedFollowers.value = data.followers
          extractionProgress.value = data.count || data.followers.length
          return true
        }
      }

      return false
    } catch (error) {
      console.error('Failed to load followers from localStorage:', error)
      return false
    }
  }

  // Clear extracted followers
  const clearFollowers = () => {
    extractedFollowers.value = []
    extractionProgress.value = 0

    if (targetUsername.value && followerType.value) {
      const key = `twitter_followers_${targetUsername.value}_${followerType.value}`
      localStorage.removeItem(key)
    }
  }

  // Reset store state
  const reset = () => {
    isExtracting.value = false
    extractionProgress.value = 0
    extractionError.value = null
    const contentStore = useContentStore()
    contentStore.clearAllContent()
  }

  return {
    // State
    isExtensionActive,
    isValidFollowersPage,
    currentUrl,
    isExtracting,
    hasStopped,
    isSaving,
    extractedFollowers,
    extractionProgress,
    extractionError,
    targetUsername,
    followerType,
    followerCount,
    error,

    // Computed
    canExtract,
    hasResults,

    // Actions
    checkExtension,
    updateUrl,
    extractFollowers,
    stopExtraction,
    clearFollowers,
    loadFollowersFromLocalStorage,
    reset
  }
})
