<script setup>
import { Loader, Check, X } from 'lucide-vue-next'

defineProps({
  message: {
    type: String,
    required: true,
  },
  type: {
    type: String,
    required: true,
    validator: (value) => ['success', 'error', 'loading'].includes(value),
  },
})
</script>

<template>
  <div
    v-if="message"
    :class="[
      'alert mt-4 text-xs font-medium backdrop-blur-sm',
      type === 'success'
        ? 'alert-success'
        : type === 'error'
          ? 'alert-error'
          : 'alert-info',
    ]"
  >
    <span v-if="type === 'loading'" class="mr-2">
      <Loader class="loading loading-spinner h-3 w-3" />
    </span>
    <span v-else-if="type === 'success'" class="mr-2">
      <Check class="h-3 w-3" />
    </span>
    <span v-else-if="type === 'error'" class="mr-2">
      <X class="h-3 w-3" />
    </span>
    {{ message }}
  </div>
</template>
