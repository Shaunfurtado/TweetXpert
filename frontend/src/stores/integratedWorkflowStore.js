// stores/integratedWorkflowStore.js
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '../services/api'
import { useContentStore } from './content'

export const useIntegratedWorkflowStore = defineStore('integratedWorkflow', () => {
  // State
  const documentText = ref('')
  const isLoading = ref(false)
  const analysisResult = ref(null)
  const rankedProfiles = ref([])
  const error = ref(null)
  const processingStep = ref('idle') // idle, document_analysis, profile_matching, completed
  const username = ref('')
  const stats = ref(null)
  const documentAnalysis = ref(null)

  // Initialize state from localStorage if available
  const initFromLocalStorage = () => {
    const savedState = localStorage.getItem('integratedWorkflowState')
    if (savedState) {
      try {
        const parsedState = JSON.parse(savedState)
        documentText.value = parsedState.documentText || ''
        analysisResult.value = parsedState.analysisResult || null
        rankedProfiles.value = parsedState.rankedProfiles || []
        processingStep.value = parsedState.processingStep || 'idle'
        username.value = parsedState.username || ''
        stats.value = parsedState.stats || null
        documentAnalysis.value = parsedState.documentAnalysis || null
      } catch (e) {
        console.error('Error parsing saved state:', e)
        clearState()
      }
    }
  }

  // Save current state to localStorage
  const saveToLocalStorage = () => {
    const stateToSave = {
      documentText: documentText.value,
      analysisResult: analysisResult.value,
      rankedProfiles: rankedProfiles.value,
      processingStep: processingStep.value,
      username: username.value,
      stats: stats.value,
      documentAnalysis: documentAnalysis.value,
    }
    localStorage.setItem('integratedWorkflowState', JSON.stringify(stateToSave))
  }

  // Clear state
  const clearState = () => {
    documentText.value = ''
    isLoading.value = false
    analysisResult.value = null
    rankedProfiles.value = []
    error.value = null
    processingStep.value = 'idle'
    username.value = ''
    stats.value = null
    documentAnalysis.value = null
    localStorage.removeItem('integratedWorkflowState')
    const contentStore = useContentStore()
    contentStore.clearAllContent()
  }

  // Check status of the integrated analysis
  const checkStatus = async () => {
    try {
      const data = await api.getIntegratedAnalysisStatus()

      if (data.success) {
        username.value = data.username

        // Determine processing step based on response
        if (data.has_ranked_profiles) {
          processingStep.value = 'completed'
        } else if (data.has_vector_store) {
          processingStep.value = 'document_analysis'
        } else {
          processingStep.value = 'idle'
        }

        // If analysis is completed, fetch the ranked profiles and document analysis
        if (processingStep.value === 'completed') {
          await fetchRankedProfiles()
          await fetchDocumentAnalysis()
        }

        error.value = null
        saveToLocalStorage()
        return true
      }
      error.value = 'Failed to get analysis status'
      processingStep.value = 'idle'
      return false
    } catch (err) {
      if (err.response?.status === 404) {
        error.value = 'Analysis not found or expired. Please try again.'
      } else {
        error.value = err.response?.data?.error || 'Error checking analysis status'
      }
      processingStep.value = 'idle'
      return false
    }
  }

  // Fetch ranked profiles
  const fetchRankedProfiles = async () => {
    if (!username.value) return

    try {
      const data = await api.getCompatibility(username.value)

      if (data.success) {
        rankedProfiles.value = data.ranked_profiles
        error.value = null
        saveToLocalStorage()
      } else {
        rankedProfiles.value = []
        error.value = data.error || 'Failed to fetch profile matches'
      }
    } catch (err) {
      // console.error('Error fetching ranked profiles:', err)
      rankedProfiles.value = []
      if (err.response?.status === 404) {
        error.value = 'No profile matches found. Please try analyzing a different document.'
      } else {
        error.value =
          err.response?.data?.error || 'An error occurred while fetching profile matches'
      }
      saveToLocalStorage()
    }
  }

  // Fetch document analysis
  const fetchDocumentAnalysis = async () => {
    if (!username.value) return

    try {
      const data = await api.getDocumentAnalysis(username.value)

      if (data.success) {
        documentAnalysis.value = data.document_analysis
        // If we don't have analysis result yet, use the one from document analysis
        if (!analysisResult.value && documentAnalysis.value) {
          analysisResult.value = documentAnalysis.value.analysis_result
        }
        saveToLocalStorage()
      }
    } catch (err) {
      console.error('Error fetching document analysis:', err)
    }
  }

  // Run the integrated analysis
  const runIntegratedAnalysis = async (text) => {
    if (!text) return

    documentText.value = text
    isLoading.value = true
    error.value = null
    processingStep.value = 'document_analysis'
    saveToLocalStorage()

    try {
      const data = await api.runIntegratedAnalysis(text)

      if (data.success) {
        analysisResult.value = data.analysis
        rankedProfiles.value = data.ranked_profiles
        username.value = data.username || username.value
        stats.value = data.stats
        processingStep.value = 'completed'

        // Fetch the complete document analysis data
        await fetchDocumentAnalysis()
      } else {
        error.value = data.error || 'Failed to complete integrated analysis'
        processingStep.value = 'idle'
      }
    } catch (err) {
      error.value = err.response?.data?.error || 'An error occurred during the integrated analysis'
      processingStep.value = 'idle'
    } finally {
      isLoading.value = false
      saveToLocalStorage()
    }
  }

  // Delete a compatibility score
  const deleteCompatibilityScore = async (profileUsername) => {
    try {
      const data = await api.deleteCompatibilityScore(username.value, profileUsername)

      if (data.success) {
        rankedProfiles.value = rankedProfiles.value.filter(
          (profile) => profile.profile_username !== profileUsername,
        )
        saveToLocalStorage()
      } else {
        error.value = data.error || 'Failed to delete compatibility score'
      }
    } catch (err) {
      error.value =
        err.response?.data?.error || 'An error occurred while deleting compatibility score'
    }
  }

  // Computed properties
  const isAnalysisCompleted = computed(() => processingStep.value === 'completed')
  const isAnalysisInProgress = computed(
    () =>
      isLoading.value ||
      processingStep.value === 'document_analysis' ||
      processingStep.value === 'profile_matching',
  )

  // Initialize from localStorage when the store is created
  initFromLocalStorage()

  return {
    // State
    documentText,
    isLoading,
    analysisResult,
    rankedProfiles,
    error,
    processingStep,
    username,
    stats,
    documentAnalysis,

    // Computed
    isAnalysisCompleted,
    isAnalysisInProgress,

    // Actions
    runIntegratedAnalysis,
    checkStatus,
    fetchRankedProfiles,
    fetchDocumentAnalysis,
    deleteCompatibilityScore,
    clearState,
  }
})
