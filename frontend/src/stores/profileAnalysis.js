import { defineStore } from 'pinia'
import { api } from '../services/api'
import { useContentStore } from './content'

export const useProfileAnalysisStore = defineStore('profileAnalysis', {
  state: () => ({
    analyses: [],
    selectedAnalysisId: null,
    isLoading: false,
    error: null
  }),

  actions: {
    clearState() {
      this.analyses = []
      this.selectedAnalysisId = null
      this.isLoading = false
      this.error = null
      const contentStore = useContentStore()
      contentStore.clearAllContent()
    },

    async fetchAnalyses() {
      this.isLoading = true
      this.error = null
      try {
        const data = await api.getProfileAnalyses()
        if (data.success) {
          this.analyses = data.analyses
        } else {
          throw new Error(data.error || 'Failed to fetch profile analyses')
        }
      } catch (error) {
        console.error('Error fetching profile analyses:', error)
        this.error = error.message
      } finally {
        this.isLoading = false
      }
    },

    async createAnalysis(name, profileData) {
      this.isLoading = true
      this.error = null
      try {
        const response = await api.getProfileAnalyses({
          method: 'POST',
          body: JSON.stringify({
            name: name,
            profile_data: profileData
          })
        })

        if (response.success) {
          this.analyses.push(response.analysis)
          return response.analysis
        } else {
          throw new Error(response.error || 'Failed to create profile analysis')
        }
      } catch (error) {
        console.error('Error creating profile analysis:', error)
        this.error = error.message
        throw error
      } finally {
        this.isLoading = false
      }
    },

    setSelectedAnalysis(id) {
      this.selectedAnalysisId = id
    },

    clearSelectedAnalysis() {
      this.selectedAnalysisId = null
    }
  }
})