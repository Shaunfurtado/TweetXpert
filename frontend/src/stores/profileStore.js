import { defineStore } from 'pinia'
import { api } from '../services/api'

export const useProfileStore = defineStore('profile', {
  state: () => ({
    isExtensionActive: false,
    currentUrl: '',
    isValidProfile: false,
    extractedProfile: null,
    analysisResult: null,
    isAnalyzing: false,
    error: null
  }),

  getters: {
    canAnalyze: (state) => state.isExtensionActive && state.isValidProfile,
    username: (state) => {
      if (!state.currentUrl) return null
      try {
        const url = new URL(state.currentUrl)
        if (url.hostname === 'x.com' || url.hostname === 'twitter.com' || url.hostname.endsWith('twitter.com')) {
          const pathParts = url.pathname.split('/').filter(part => part)
          if (pathParts.length === 1) {
            const username = pathParts[0]
            return username && !['home', 'explore', 'notifications', 'messages', 'settings'].includes(username) ? username : null
          }
          return null
        }
        return null
      } catch {
        return null
      }
    }
  },

  actions: {
    clearState() {
      this.isExtensionActive = false
      this.currentUrl = ''
      this.isValidProfile = false
      this.extractedProfile = null
      this.analysisResult = null
      this.isAnalyzing = false
      this.error = null
    },

    async checkExtension() {
      await this.getCurrentTabUrl()

      try {
        if (typeof chrome === 'undefined' || !chrome.runtime) {
          this.isExtensionActive = false
          this.isValidProfile = false
          return
        }

        this.isExtensionActive = true
        this.isValidProfile = this.validateProfile(this.currentUrl)

        try {
          const validateResponse = await chrome.runtime.sendMessage({
            action: 'validateProfile'
          }).catch(() => ({ isValid: this.isValidProfile }))

          this.isValidProfile = validateResponse?.isValid || this.isValidProfile
        } catch (error) {
          console.warn('Profile validation error:', error)
        }
      } catch (error) {
        console.error('Extension check error:', error)
        this.isExtensionActive = false
        this.isValidProfile = false
      }
    },

    validateProfile(url) {
      try {
        const parsedUrl = new URL(url)
        return parsedUrl.hostname.match(/^(www\.)?(twitter\.com|x\.com)$/i) !== null &&
          parsedUrl.pathname.match(/^\/([a-zA-Z0-9_]+)\/?$/i) !== null &&
          !['home', 'explore', 'notifications', 'messages', 'settings'].includes(parsedUrl.pathname.split('/').filter(Boolean).pop())
      } catch {
        return false
      }
    },

    async getCurrentTabUrl() {
      if (typeof chrome === 'undefined' || !chrome.tabs) {
        return
      }

      try {
        const tabs = await chrome.tabs.query({ active: true, currentWindow: true })

        if (tabs && tabs.length > 0) {
          this.currentUrl = tabs[0].url
        }
      } catch (error) {
        console.error('Error getting current tab URL:', error)
      }
    },

    updateUrl(url) {
      if (url) {
        this.currentUrl = url
      } else {
        this.getCurrentTabUrl()
      }

      this.checkExtension()
    },

    async extractProfile() {
      if (!this.canAnalyze) return

      try {
        this.isAnalyzing = true
        this.error = null

        // First check if the content script is loaded
        const tabs = await chrome.tabs.query({ active: true, currentWindow: true })
        if (!tabs || !tabs.length) {
          throw new Error('No active tab found')
        }

        // Attempt to inject the script if it's not already there
        try {
          await chrome.scripting.executeScript({
            target: { tabId: tabs[0].id },
            files: ['analyzeProfile.js']
          })
        } catch (injectError) {
          console.warn('Script might already be injected:', injectError)
          // Continue anyway, as the error might just be that the script is already there
        }

        // Now try to extract the profile with a timeout
        const extractedData = await new Promise((resolve, reject) => {
          const timeoutId = setTimeout(() => {
            reject(new Error('Profile extraction timed out'))
          }, 5000) // 5 second timeout

          chrome.tabs.sendMessage(tabs[0].id, { action: 'extractProfile' }, (response) => {
            clearTimeout(timeoutId)
            if (chrome.runtime.lastError) {
              reject(new Error(chrome.runtime.lastError.message))
            } else {
              resolve(response)
            }
          })
        })

        if (!extractedData) {
          throw new Error('No response from extension')
        }

        if (!extractedData.success) {
          throw new Error(extractedData.error || 'Failed to extract profile data')
        }

        if (!extractedData.data) {
          throw new Error('No profile data received')
        }

        // Store the profile data with the current username
        const currentUsername = extractedData.data.handle
        if (currentUsername) {
          // Store in localStorage via the content script
          try {
            await chrome.tabs.sendMessage(tabs[0].id, {
              action: 'storeProfileLocally',
              username: currentUsername,
              data: extractedData.data
            })
          } catch (storageError) {
            console.warn('Could not store profile locally:', storageError)
            // Continue anyway as this is not critical
          }
        }

        this.extractedProfile = extractedData.data

        const result = await api.analyzeProfile(extractedData.data)

        if (!result.success) {
          throw new Error(result.error || 'Failed to analyze profile')
        }

        this.analysisResult = result.profile_analysis
      } catch (error) {
        this.error = error.message
        console.error('Profile analysis error:', error)
      } finally {
        this.isAnalyzing = false
      }
    },

    reset() {
      this.extractedProfile = null
      this.analysisResult = null
      this.error = null
    }
  }
})
