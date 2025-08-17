<template>
  <div class="container mx-auto px-2 py-2 max-w-full">
    <div class="text-center space-y-1">
      <p class="text-sm opacity-80 mb-4">
        Find your ideal audience by comparing your service offerings against extracted followers to
        rank potential clients by compatibility
      </p>
    </div>

    <!-- Document Input Section -->
    <div v-if="!store.isAnalysisInProgress && !store.isAnalysisCompleted" class="mb-4">
      <h2 class="text-lg font-bold mb-2">Analyze Document & Match Profiles</h2>
      <div class="form-control w-full mb-2">
        <textarea
          v-model="documentText"
          id="document"
          rows="4"
          class="textarea textarea-bordered w-full"
          placeholder="Enter document text to analyze and find matching profiles"
        ></textarea>
      </div>
      <div class="flex justify-between items-center">
        <button
          @click="runAnalysis"
          :disabled="store.isLoading || !documentText"
          class="btn btn-primary btn-sm"
        >
          {{ store.isLoading ? 'Processing...' : 'Start Analysis' }}
        </button>
        <button v-if="store.documentText" @click="store.clearState" class="btn btn-ghost btn-sm">
          Clear
        </button>
      </div>
    </div>

    <!-- Processing Status -->
    <div v-if="store.isAnalysisInProgress" class="mb-4">
      <div class="flex flex-col items-center justify-center py-4">
        <div class="radial-progress text-primary animate-spin" style="--value: 70"></div>
        <p class="mt-2 text-sm">
          {{ getProcessingStatusMessage() }}
        </p>
      </div>
    </div>

    <!-- Results Section -->
    <div v-if="store.isAnalysisCompleted" class="space-y-4">
      <!-- Analysis Results Section -->
      <div class="collapse collapse-arrow bg-base-200">
        <input type="checkbox" :checked="showAnalysisSection" @change="toggleAnalysisSection" />
        <div class="collapse-title font-medium">Document Analysis Results</div>
        <div class="collapse-content pt-0">
          <!-- Core Terminology -->
          <div class="mb-4">
            <h3 class="text-sm font-medium mb-2">Core Terminology</h3>
            <div class="flex flex-wrap gap-1">
              <span
                v-for="term in store.analysisResult?.core_terminology"
                :key="term"
                class="badge badge-sm badge-primary"
              >
                {{ term }}
              </span>
            </div>
          </div>

          <!-- Semantic Network -->
          <div class="mb-4">
            <h3 class="text-sm font-medium mb-2">Semantic Network</h3>
            <div class="space-y-2">
              <div>
                <h4 class="text-xs font-medium mb-1">Synonyms & Variations</h4>
                <div class="flex flex-wrap gap-1">
                  <span
                    v-for="term in store.analysisResult?.semantic_network?.synonyms || []"
                    :key="term"
                    class="badge badge-sm badge-success"
                  >
                    {{ term }}
                  </span>
                </div>
              </div>
              <div>
                <h4 class="text-xs font-medium mb-1">Technical Terms</h4>
                <div class="flex flex-wrap gap-1">
                  <span
                    v-for="term in store.analysisResult?.semantic_network?.technical_terms || []"
                    :key="term"
                    class="badge badge-sm badge-info"
                  >
                    {{ term }}
                  </span>
                </div>
              </div>
              <div>
                <h4 class="text-xs font-medium mb-1">Industry Jargon</h4>
                <div class="flex flex-wrap gap-1">
                  <span
                    v-for="term in store.analysisResult?.semantic_network?.industry_jargon || []"
                    :key="term"
                    class="badge badge-sm badge-warning"
                  >
                    {{ term }}
                  </span>
                </div>
              </div>
            </div>
          </div>

          <!-- Contextual Patterns -->
          <div class="mb-4">
            <h3 class="text-sm font-medium mb-2">Contextual Patterns</h3>
            <div class="flex flex-wrap gap-1">
              <span
                v-for="pattern in store.analysisResult?.contextual_patterns || []"
                :key="pattern"
                class="text-xs p-1 bg-base-200 rounded-lg block"
              >
                {{ pattern }}
              </span>
            </div>
          </div>

          <!-- Conceptual Taxonomy -->
          <div class="mb-4">
            <h3 class="text-sm font-medium mb-2">Conceptual Taxonomy</h3>
            <div class="space-y-2">
              <template
                v-for="(terms, clusterName) in store.analysisResult?.conceptual_taxonomy || {}"
                :key="clusterName"
              >
                <div>
                  <h4 class="text-xs font-medium mb-1">{{ clusterName }}</h4>
                  <div class="flex flex-wrap gap-1">
                    <span v-for="term in terms" :key="term" class="badge badge-sm badge-secondary">
                      {{ term }}
                    </span>
                  </div>
                </div>
              </template>
            </div>
          </div>

          <!-- Audience Profile -->
          <div class="mb-4">
            <h3 class="text-sm font-medium mb-2">Audience Profile</h3>
            <div class="space-y-2">
              <div>
                <h4 class="text-xs font-medium mb-1">Professional Indicators</h4>
                <div class="flex flex-wrap gap-1">
                  <span
                    v-for="indicator in store.analysisResult?.audience_profile
                      ?.professional_indicators || []"
                    :key="indicator"
                    class="badge badge-sm badge-primary"
                  >
                    {{ indicator }}
                  </span>
                </div>
              </div>
              <div>
                <h4 class="text-xs font-medium mb-1">Interest Patterns</h4>
                <div class="flex flex-wrap gap-1">
                  <span
                    v-for="pattern in store.analysisResult?.audience_profile?.interest_patterns ||
                    []"
                    :key="pattern"
                    class="badge badge-sm badge-accent"
                  >
                    {{ pattern }}
                  </span>
                </div>
              </div>
              <div>
                <h4 class="text-xs font-medium mb-1">Demographic Signals</h4>
                <div class="flex flex-wrap gap-1">
                  <span
                    v-for="signal in store.analysisResult?.audience_profile?.demographic_signals ||
                    []"
                    :key="signal"
                    class="badge badge-sm badge-accent"
                  >
                    {{ signal }}
                  </span>
                </div>
              </div>
              <div>
                <h4 class="text-xs font-medium mb-1">Geographic Terms</h4>
                <div class="flex flex-wrap gap-1">
                  <span
                    v-for="term in store.analysisResult?.audience_profile?.geographic_terms || []"
                    :key="term"
                    class="badge badge-sm badge-error"
                  >
                    {{ term }}
                  </span>
                </div>
              </div>
            </div>
          </div>

          <!-- Practical Applications -->
          <div>
            <h3 class="text-sm font-medium mb-2">Practical Applications</h3>
            <div class="space-y-2">
              <div>
                <h4 class="text-xs font-medium mb-1">Example Phrases</h4>
                <div class="flex flex-wrap gap-1">
                  <span
                    v-for="phrase in store.analysisResult?.practical_applications
                      ?.example_phrases || []"
                    :key="phrase"
                    class="text-xs p-1 bg-base-200 rounded-lg block"
                  >
                    {{ phrase }}
                  </span>
                </div>
              </div>
              <div>
                <h4 class="text-xs font-medium mb-1">Hashtags</h4>
                <div class="flex flex-wrap gap-1">
                  <span
                    v-for="hashtag in store.analysisResult?.practical_applications?.hashtags || []"
                    :key="hashtag"
                    class="badge badge-sm badge-secondary"
                  >
                    {{ hashtag }}
                  </span>
                </div>
              </div>
              <div>
                <h4 class="text-xs font-medium mb-1">Search Queries</h4>
                <div class="flex flex-wrap gap-1">
                  <span
                    v-for="query in store.analysisResult?.practical_applications?.search_queries ||
                    []"
                    :key="query"
                    class="badge badge-sm badge-neutral"
                  >
                    {{ query }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Profile Matching Results -->
      <div class="collapse collapse-arrow bg-base-200">
        <input type="checkbox" :checked="showProfilesSection" @change="toggleProfilesSection" />
        <div class="collapse-title font-medium flex justify-between items-center">
          <span>Profile Matches</span>
          <span class="text-xs text-base-content/70" v-if="store.stats">
            {{ store.stats.processed }}/{{ store.stats.total_followers }}
          </span>
        </div>
        <div class="collapse-content pt-0">
          <div v-if="store.rankedProfiles.length > 0" class="overflow-x-auto">
            <table class="table table-compact w-full">
              <thead>
                <tr>
                  <th class="text-xs">Username</th>
                  <th class="text-xs">Match</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="profile in store.rankedProfiles" :key="profile.profile_username">
                  <td class="text-sm">{{ profile.profile_username }}</td>
                  <td>
                    <div class="flex items-center gap-2">
                      <progress
                        class="progress progress-primary w-16 h-2"
                        :value="profile.compatibility_score * 100"
                        max="100"
                      ></progress>
                      <span class="text-xs"
                        >{{ Math.round(profile.compatibility_score * 100) }}%</span
                      >
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <div v-else class="text-sm text-base-content/70 py-2">
            No matching profiles found. Try analyzing a different document or check if you have
            followers data available.
          </div>
        </div>
      </div>

      <!-- Start New Analysis Button -->
      <div class="flex justify-center">
        <button @click="startNewAnalysis" class="btn btn-primary btn-sm">Start New Analysis</button>
      </div>
    </div>

    <!-- Error Message -->
    <div v-if="store.error" class="alert alert-error alert-sm mb-4" role="alert">
      <svg
        xmlns="http://www.w3.org/2000/svg"
        class="stroke-current shrink-0 h-4 w-4"
        fill="none"
        viewBox="0 0 24 24"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          d="M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z"
        />
      </svg>
      <span class="text-sm">{{ store.error }}</span>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useIntegratedWorkflowStore } from '../stores/integratedWorkflowStore'

const store = useIntegratedWorkflowStore()
const documentText = ref('')
const showAnalysisSection = ref(true)
const showProfilesSection = ref(true)
const statusCheckInterval = ref(null)

const maxRetries = 12 // Maximum number of retries (1 minute total)
let retryCount = 0

const startStatusChecking = async () => {
  await store.checkStatus()
  if (store.processingStep !== 'completed' && store.processingStep !== 'idle') {
    statusCheckInterval.value = setInterval(async () => {
      const success = await store.checkStatus()
      retryCount++

      if (success && store.processingStep === 'completed' || store.error || retryCount >= maxRetries) {
        clearInterval(statusCheckInterval.value)
        statusCheckInterval.value = null
        if (retryCount >= maxRetries && !store.error) {
          store.error = 'Analysis timed out. Please try again.'
          store.processingStep = 'idle'
        }
      }
    }, 5000) // Check every 5 seconds
  }
}

onMounted(async () => {
  if (store.documentText) {
    documentText.value = store.documentText
  }
  await startStatusChecking()
})

onUnmounted(() => {
  if (statusCheckInterval.value) {
    clearInterval(statusCheckInterval.value)
  }
})

const runAnalysis = async () => {
  if (!documentText.value) return
  await store.runIntegratedAnalysis(documentText.value)
}

const startNewAnalysis = () => {
  store.clearState()
  documentText.value = ''
}

const toggleAnalysisSection = () => {
  showAnalysisSection.value = !showAnalysisSection.value
}

const toggleProfilesSection = () => {
  showProfilesSection.value = !showProfilesSection.value
}

const getProcessingStatusMessage = () => {
  if (store.processingStep === 'document_analysis') {
    return 'Analyzing document and generating keyword embeddings...'
  } else if (store.processingStep === 'profile_matching') {
    return 'Matching profiles based on document analysis...'
  }
  return 'Processing your request...'
}
</script>
