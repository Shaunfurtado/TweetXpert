<script setup>
import { ref } from 'vue'
import { Loader } from 'lucide-vue-next'

const props = defineProps({
  isProcessing: {
    type: Boolean,
    required: true,
  },
})

const emit = defineEmits(['process'])

const handleClick = () => {
  emit('process')
}
</script>

<template>
  <button
    @click="handleClick"
    :disabled="isProcessing"
    class="btn btn-primary w-full normal-case transition-transform hover:-translate-y-1 active:translate-y-1 disabled:hover:translate-y-0"
  >
    <span class="flex items-center justify-center">
      <Loader
        v-if="isProcessing"
        class="animate-spin mr-1.5 h-3.5 w-3.5 opacity-90"
      />
      {{ isProcessing ? 'Processing...' : 'Process Content' }}
    </span>
  </button>
</template>
