<script setup>
import TweetDisplay from './TweetDisplay.vue'
import { ref } from 'vue'
import { ChevronDown, Trash2 } from 'lucide-vue-next'
import { api } from '../services/api'

const props = defineProps({
  tweets: {
    type: Array,
    required: true,
  },
})

const emit = defineEmits(['deleteTweet'])

// Track which tweets are expanded
const expandedTweets = ref({})

const toggleExpand = (tweetId) => {
  expandedTweets.value[tweetId] = !expandedTweets.value[tweetId]
}

const handleDelete = async (tweetId) => {
  try {
    const data = await api.deleteTweet(tweetId)

    if (data.success) {
      emit('deleteTweet', tweetId)
    } else {
      throw new Error(data.error || 'Failed to delete tweet')
    }
  } catch (error) {
    console.error('Error deleting tweet:', error)
    throw error
  }
}

// Function to truncate text for preview
const truncateText = (text, maxLength = 100) => {
  if (text.length <= maxLength) return text
  return text.substring(0, maxLength) + '...'
}
</script>

<template>
  <section v-if="tweets.length > 0" class="container p-2">
    <h2 class="text-lg font-bold text-primary flex items-center gap-2 mb-2">
      Individual Tweets
    </h2>
    <div class="space-y-2">
      <div
        v-for="tweet in tweets"
        :key="tweet.id"
        class="border-b border-gray-200 last:border-b-0"
      >
        <!-- Tweet Header - Always Visible -->
        <div
          @click="toggleExpand(tweet.id)"
          class="py-3 px-2 flex justify-between hover:bg-base-200/50 items-start cursor-pointer rounded-t transition-colors duration-200"
        >
          <div class="flex-1">
            <div class="flex justify-between items-center mb-1">
              <div class="flex items-center gap-2">
                <span class="text-sm text-gray-500">{{
                  new Date(tweet.timestamp).toLocaleString()
                }}</span>
                </div>
                <div class="flex items-center gap-2">
                <button
                  v-if="expandedTweets[tweet.id]"
                  @click.stop="handleDelete(tweet.id)"
                  class="btn btn-ghost btn-xs hover:btn-error"
                  title="Delete Tweet"
                >
                  <Trash2 class="w-3 h-3" />
                </button>

              <ChevronDown
                class="w-5 h-5 text-indigo-600 transition-transform duration-200"
                :class="{ 'transform rotate-180': expandedTweets[tweet.id] }"
              /></div>
            </div>
            <!-- Preview of tweet content when collapsed -->
            <p v-if="!expandedTweets[tweet.id]" class="text-sm text-base-content/80 line-clamp-2">
              {{ truncateText(tweet.content) }}
            </p>
          </div>
        </div>

        <!-- Expandable Content -->
        <div v-if="expandedTweets[tweet.id]" class="pt-0 pb-3 px-2 rounded-b">
          <TweetDisplay :tweet="tweet.content" />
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
