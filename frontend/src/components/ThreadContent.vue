<script setup>
import { ref, onMounted } from 'vue'
import { Eraser, Copy, Check } from 'lucide-vue-next'
import ProcessingButton from './ProcessingButton.vue'
import StatusMessage from './StatusMessage.vue'
import { useContentStore } from '../stores/content'
import { useProfileAnalysisStore } from '../stores/profileAnalysis'
import { api } from '../services/api'

const store = useContentStore()
const profileAnalysisStore = useProfileAnalysisStore()
const isProcessing = ref(false)
const statusMessage = ref('')
const statusType = ref('')
const thread = ref([])
const generationId = ref(null)
const threadId = ref(null)

// Initialize store and local state from localStorage
onMounted(() => {
  store.initializeStore()
  thread.value = store.thread.content
  generationId.value = store.thread.generationId
  threadId.value = store.thread.threadId
  profileAnalysisStore.fetchAnalyses()
})

function showStatus(message, type) {
  statusMessage.value = message
  statusType.value = type
}

function clearContent() {
  store.clearThread()
  thread.value = []
  generationId.value = null
  threadId.value = null
  statusMessage.value = ''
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

async function generateThread() {
  try {
    showStatus('Generating thread...', 'loading')
    const data = await api.generateThread(profileAnalysisStore.selectedAnalysisId)

    if (data.success) {
      thread.value = data.thread.thread
      generationId.value = data.generation_id
      threadId.value = data.thread_id
      store.setThread(data.thread.thread, data.generation_id, data.thread_id)
      showStatus('Thread generated successfully!', 'success')
    } else {
      throw new Error(data.error || 'Failed to generate thread')
    }
  } catch (error) {
    console.error('Error generating thread:', error)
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

    await generateThread()
  } catch (error) {
    console.error('Process failed:', error)
  } finally {
    isProcessing.value = false
  }
}

const copySuccess = ref({})

const copyToClipboard = async (text, position) => {
  try {
    await navigator.clipboard.writeText(text)
    copySuccess.value[position] = true
    setTimeout(() => {
      copySuccess.value[position] = false
    }, 2000)
  } catch (error) {
    console.error('Failed to copy tweet:', error)
    showStatus('Failed to copy tweet', 'error')
  }
}
</script>

<template>
  <div class="container mx-auto p-4">
    <div class="flex justify-between items-center mb-4">
      <h2 class="text-lg font-bold text-primary">
        Thread Generator
      </h2>
      <button
        v-if="thread.length"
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
          class="select select-primary w-full"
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

    <!-- Thread Display -->
    <div v-if="thread.length" class="space-y-3 mt-4">
      <div
        v-for="(tweet, index) in thread"
        :key="index"
        class="card bg-base-100 shadow-sm"
      >
        <div class="card-body p-3">
          <div class="flex justify-between items-start mb-2">
            <span class="badge badge-primary">Tweet {{ index + 1 }}</span>
            <div class="flex gap-2">
              <button
                @click="copyToClipboard(tweet.tweet, index)"
                class="btn btn-xs btn-outline btn-primary"
                :class="{ 'btn-success': copySuccess[index] }"
              >
                <span class="flex items-center">
                  <Copy v-if="!copySuccess[index]" class="w-3 h-3 mr-1" />
                  <Check v-else class="w-3 h-3 mr-1" />
                  {{ copySuccess[index] ? 'Copied!' : 'Copy' }}
                </span>
              </button>
              <a
                :href="`https://twitter.com/intent/post?text=${encodeURIComponent(tweet.tweet)}`"
                target="_blank"
                rel="noopener noreferrer"
                class="btn btn-xs btn-outline btn-info"
              >
                <svg class="w-3 h-3 mr-1" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"></path>
                </svg>
                Share
              </a>
            </div>
          </div>
          <div class="bg-base-100 rounded-box border border-base-300 p-3">
            <p class="text-base-content whitespace-pre-wrap">{{ tweet.tweet }}</p>
          </div>
          <div
            v-if="tweet.transition && index < thread.length - 1"
            class="divider divider-vertical text-xs italic text-base-content/60"
          >
            {{ tweet.transition }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
