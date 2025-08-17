<script setup>
import { ref } from 'vue'
import { ChevronDown, Trash2, Copy, Check } from 'lucide-vue-next'
import { api } from '../services/api'

const props = defineProps({
  threads: {
    type: Array,
    required: true,
  },
})

const emit = defineEmits(['deleteThread'])

// Track which threads are expanded
const expandedThreads = ref({})

const toggleExpand = (threadId) => {
  expandedThreads.value[threadId] = !expandedThreads.value[threadId]
}

const handleDelete = async (threadId) => {
  try {
    const data = await api.deleteThread(threadId)

    if (data.success) {
      emit('deleteThread', threadId)
    } else {
      throw new Error(data.error || 'Failed to delete thread')
    }
  } catch (error) {
    console.error('Error deleting thread:', error)
    throw error
  }
}

// Function to get preview of the first tweet in thread
const getThreadPreview = (thread) => {
  if (thread.tweets && thread.tweets.length > 0) {
    const firstTweet = thread.tweets[0].content
    if (firstTweet.length > 100) {
      return firstTweet.substring(0, 100) + '...'
    }
    return firstTweet
  }
  return 'No content'
}

const copySuccess = ref({})

const copyToClipboard = async (text, tweetId) => {
  try {
    await navigator.clipboard.writeText(text)
    copySuccess.value[tweetId] = true
    setTimeout(() => {
      copySuccess.value[tweetId] = false
    }, 2000)
  } catch (error) {
    console.error('Failed to copy tweet:', error)
  }
}
</script>

<template>
  <section v-if="threads.length > 0" class="container p-2">
    <h2 class="text-lg font-bold text-primary flex items-center gap-2 mb-2">
      Thread Collections
    </h2>
    <div class="space-y-2">
      <div
        v-for="thread in threads"
        :key="thread.id"
        class="border-b border-base-200 last:border-b-0 pb-2"
      >
        <!-- Thread Header -->
        <div
          @click="toggleExpand(thread.id)"
          class="py-2 px-2 cursor-pointer hover:bg-base-200/50 rounded transition-colors duration-200"
        >
          <div class="flex justify-between items-center mb-1">
            <div class="flex items-center gap-2">
              <span class="text-xs text-base-content/70">{{
                new Date(thread.timestamp).toLocaleString()
              }}</span>
              <span class="badge badge-sm badge-primary">
                {{ thread.tweets ? thread.tweets.length : 0 }} tweets
              </span>
            </div>
            <div class="flex items-center gap-2">
              <button
                v-if="expandedThreads[thread.id]"
                @click.stop="handleDelete(thread.id)"
                class="btn btn-ghost btn-xs hover:btn-error"
                title="Delete Thread"
              >
                <Trash2 class="w-3 h-3" />
              </button>
              <ChevronDown
                class="w-4 h-4 text-primary transition-transform duration-200"
                :class="{ 'transform rotate-180': expandedThreads[thread.id] }"
              />
            </div>
          </div>
          <!-- Preview when collapsed -->
          <p v-if="!expandedThreads[thread.id]" class="text-sm text-base-content/80 line-clamp-2">
            {{ getThreadPreview(thread) }}
          </p>
        </div>

        <!-- Expanded Content -->
        <div v-if="expandedThreads[thread.id]" class="space-y-2 mt-2 px-2">
          <div
            v-for="tweet in thread.tweets"
            :key="tweet.position"
            class="bg-base-100 border border-base-200 rounded p-2"
          >
            <div class="flex justify-between items-start mb-2">
              <span class="badge badge-sm badge-primary">Tweet {{ tweet.position }}</span>
              <div class="flex gap-1">
                <button
                  @click="copyToClipboard(tweet.content, tweet.position)"
                  class="btn btn-xs btn-outline btn-primary"
                  :class="{ 'btn-success': copySuccess[tweet.position] }"
                >
                  <span class="flex items-center">
                    <Copy v-if="!copySuccess[tweet.position]" class="w-3 h-3 mr-1" />
                    <Check v-else class="w-3 h-3 mr-1" />
                    {{ copySuccess[tweet.position] ? 'Copied!' : 'Copy' }}
                  </span>
                </button>
                <a
                  :href="`https://twitter.com/intent/post?text=${encodeURIComponent(tweet.content)}`"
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
            <p class="text-sm text-base-content whitespace-pre-wrap">{{ tweet.content }}</p>
            <div
              v-if="tweet.transition"
              class="mt-2 text-xs italic text-base-content/60 border-l-2 border-primary/30 pl-2"
            >
              {{ tweet.transition }}
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
