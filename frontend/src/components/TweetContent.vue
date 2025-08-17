<script setup>
import { ref, onMounted } from 'vue'
import { useContentStore } from '../stores/content'
import { useProfileAnalysisStore } from '../stores/profileAnalysis'
import { Eraser } from 'lucide-vue-next'
import ProcessingButton from './ProcessingButton.vue'
import StatusMessage from './StatusMessage.vue'
import TweetDisplay from './TweetDisplay.vue'
import { api } from '../services/api'

const store = useContentStore()
const profileAnalysisStore = useProfileAnalysisStore()
const isProcessing = ref(false)
const statusMessage = ref('')
const statusType = ref('')
const tweet = ref('')
const generationId = ref(null)

// Initialize store and local state from localStorage
onMounted(() => {
  store.initializeStore()
  tweet.value = store.tweet.content
  generationId.value = store.tweet.generationId
  profileAnalysisStore.fetchAnalyses()
})

function showStatus(message, type) {
  statusMessage.value = message
  statusType.value = type
}

async function handleExtraction(type) {
  try {
    showStatus(`Extracting ${type} page content...`, 'loading')

    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true })

    if (!tab) {
      throw new Error('No active tab found')
    }

    if (!tab.url || tab.url.startsWith('chrome://') || tab.url.startsWith('edge://')) {
      throw new Error('Cannot access this page due to browser restrictions')
    }

    try {
      await chrome.scripting.executeScript({
        target: { tabId: tab.id },
        files: ['html2canvas.min.js', 'content.js'],
      })

      const verifyConnection = async () => {
        try {
          await Promise.race([
            chrome.tabs.sendMessage(tab.id, { action: 'ping' }),
            new Promise((_, reject) => setTimeout(() => reject(new Error('Ping timeout')), 2000)),
          ])
          return true
        } catch {
          return false
        }
      }

      let connected = false
      for (let i = 0; i < 5; i++) {
        connected = await verifyConnection()
        if (connected) break
        await new Promise((resolve) => setTimeout(resolve, 500))
      }

      if (!connected) {
        throw new Error('Could not establish connection with content script')
      }
    } catch (err) {
      if (!err.message.includes('The content script has already been injected')) {
        throw err
      }
    }

    const timeout = 15000
    const response = await Promise.race([
      chrome.tabs.sendMessage(tab.id, {
        action: type === 'full' ? 'extractFullPage' : 'extractCurrentView',
      }),
      new Promise((_, reject) =>
        setTimeout(
          () => reject(new Error('Connection timeout - Please refresh the page and try again')),
          timeout,
        ),
      ),
    ])

    if (response && response.success) {
      await chrome.runtime.sendMessage({
        action: 'saveContent',
        content: response.content,
        metadata: {
          url: tab.url,
          timestamp: new Date().toISOString(),
          type: type,
        },
      })

      showStatus(
        `${type === 'full' ? 'Full page' : 'Current view'} content extracted successfully!`,
        'success',
      )
    } else {
      throw new Error(response?.error || 'Failed to extract content')
    }
  } catch (error) {
    console.error('Extraction error:', error)
    showStatus(`Error: ${error.message}`, 'error')
    throw error
  }
}

function clearContent() {
  store.clearTweet()
  tweet.value = ''
  generationId.value = null
  statusMessage.value = ''
}

async function generateTweet() {
  try {
    showStatus('Generating tweet...', 'loading')
    const data = await api.generateTweet(profileAnalysisStore.selectedAnalysisId)

    if (data.success) {
      tweet.value = data.tweet
      generationId.value = data.generation_id
      store.setTweet(data.tweet, data.generation_id)
      showStatus('Tweet generated successfully!', 'success')
    } else {
      throw new Error(data.error || 'Failed to generate tweet')
    }
  } catch (error) {
    console.error('Error generating tweet:', error)
    showStatus(`Error: ${error.message}`, 'error')
    throw error
  }
}

async function processAll() {
  if (isProcessing.value) return

  isProcessing.value = true
  try {
    await handleExtraction('full')
    await new Promise((resolve) => setTimeout(resolve, 1000))

    await handleExtraction('current')
    await new Promise((resolve) => setTimeout(resolve, 1000))

    await generateTweet()
  } catch (error) {
    console.error('Process failed:', error)
  } finally {
    isProcessing.value = false
  }
}
</script>

<template>
  <div class="w-full max-w-4xl px-4 py-4">
    <div class="flex justify-between items-center mb-4">
      <h2 class="text-lg font-bold text-primary">
        Tweet Generator
      </h2>
      <button
        v-if="tweet"
        @click="clearContent"
        class="btn btn-ghost btn-circle hover:btn-error"
        title="Clear content"
      >
      <Eraser class="w-4 h-4" />
      </button>
    </div>

    <!-- Profile Analysis Selection -->
    <div class="mb-3">
      <fieldset class="fieldset">
        <legend class="fieldset-legend">Select Profile Style</legend>
      <select
        id="profileAnalysis"
        v-model="profileAnalysisStore.selectedAnalysisId"
        class="select select-primary"
      >
        <option :value="null">Use Default Profile</option>
        <option
          v-for="analysis in profileAnalysisStore.analyses"
          :key="analysis.id"
          :value="analysis.id"
        >
          {{ analysis.name }}
        </option>
      </select>
    </fieldset>
    </div>

    <ProcessingButton :is-processing="isProcessing" @process="processAll" />
    <StatusMessage v-if="statusMessage" :message="statusMessage" :type="statusType" />
    <TweetDisplay v-if="tweet" :tweet="tweet" />
  </div>
</template>
