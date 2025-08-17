<script setup>
import { ref } from 'vue'
import { Copy, Check } from 'lucide-vue-next'

const props = defineProps({
  tweet: {
    type: String,
    required: true,
  },
  transition: {
    type: String,
    default: null
  },
  position: {
    type: Number,
    default: null
  },
  total: {
    type: Number,
    default: null
  }
})

const copySuccess = ref(false)

const copyToClipboard = async () => {
  try {
    await navigator.clipboard.writeText(props.tweet)
    copySuccess.value = true
    setTimeout(() => {
      copySuccess.value = false
    }, 2000)
  } catch (error) {
    console.error('Failed to copy tweet:', error)
  }
}
</script>

<template>
  <div v-if="tweet" class="space-y-2 mt-2 bg-base-100 border border-base-200 rounded p-2">
    <div class="flex justify-between items-start mb-2">
      <span v-if="position" class="badge badge-sm badge-primary">
        Tweet {{ position }} of {{ total }}
      </span>
      <div class="flex gap-1">
        <button
          @click="copyToClipboard"
          class="btn btn-xs btn-outline btn-primary"
          :class="{ 'btn-success': copySuccess }"
        >
          <span class="flex items-center">
            <Copy v-if="!copySuccess" class="w-3 h-3 mr-1" />
            <Check v-else class="w-3 h-3 mr-1" />
            {{ copySuccess ? 'Copied!' : 'Copy' }}
          </span>
        </button>
        <a
          :href="`https://twitter.com/intent/post?text=${encodeURIComponent(tweet)}`"
          target="_blank"
          rel="noopener noreferrer"
          class="btn btn-xs btn-outline btn-info"
        >
          <svg class="w-3 h-3 mr-1" fill="currentColor" viewBox="0 0 24 24">
            <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z" />
          </svg>
          Share
        </a>
      </div>
    </div>
    <p class="text-sm text-base-content whitespace-pre-wrap">{{ tweet }}</p>
    <div
      v-if="transition"
      class="mt-2 text-xs italic text-base-content/60 border-l-2 border-primary/30 pl-2"
    >
      {{ transition }}
    </div>
  </div>
</template>
