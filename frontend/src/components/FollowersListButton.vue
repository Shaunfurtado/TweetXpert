<script setup>
import { useFollowersStore } from '../stores/followersStore'
import { Loader, StopCircle, CheckCircle, XCircle } from 'lucide-vue-next'
import { ref, watch } from 'vue'

const store = useFollowersStore()
const saveStatus = ref('')

const handleExtract = async () => {
  await store.extractFollowers()
}

const handleStop = () => {
  saveStatus.value = ''
  store.stopExtraction()
}

// Watch for changes in the saving state and error state
watch(() => store.isSaving, (newValue, oldValue) => {
  if (oldValue === true && newValue === false) {
    if (store.error) {
      saveStatus.value = 'error'
      setTimeout(() => saveStatus.value = '', 3000)
    } else {
      saveStatus.value = 'success'
      setTimeout(() => {
        saveStatus.value = ''
        store.reset()
      }, 2000)
    }
  }
})
</script>

<template>
  <div class="flex gap-2 w-full">
    <button
      v-if="!store.isExtracting && !store.hasStopped"
      @click="handleExtract"
      :disabled="!store.canExtract"
      class="btn btn-primary flex-grow normal-case transition-transform hover:-translate-y-1 active:translate-y-1 disabled:hover:translate-y-0"
    >
      Extract Followers
    </button>

    <div v-else-if="store.isExtracting" class="flex gap-2 w-full">
      <button
        class="btn btn-primary flex-grow normal-case opacity-80"
        disabled
      >
        <Loader
          class="animate-spin -ml-1 mr-3 h-5 w-5 text-white"
        />
        Extracting... {{ store.followerCount > 0 ? `(${store.followerCount})` : '' }}
      </button>

      <button
        @click="handleStop"
        class="btn btn-error"
        title="Stop extraction"
      >
        <StopCircle class="h-5 w-5" />
      </button>
    </div>

    <!-- Status Message After Stopping -->
    <div v-else-if="store.hasStopped && store.followerCount > 0" class="flex gap-2 w-full">
      <div
        :class="{
          'bg-success text-success-content': saveStatus === 'success',
          'bg-error text-error-content': saveStatus === 'error',
          'bg-info text-info-content': saveStatus === 'saving' || !saveStatus,
          'flex items-center justify-center w-full py-2 px-4 rounded-lg': true
        }"
      >
        <Loader v-if="store.isSaving" class="animate-spin mr-3 h-5 w-5" />
        <CheckCircle v-else-if="saveStatus === 'success'" class="mr-3 h-5 w-5" />
        <XCircle v-else-if="saveStatus === 'error'" class="mr-3 h-5 w-5" />
        <span>
          {{
            store.isSaving ? 'Saving followers data...' :
            saveStatus === 'success' ? 'Followers saved successfully!' :
            saveStatus === 'error' ? 'Failed to save followers: ' + store.error :
            'Processing followers data...'
          }}
        </span>
      </div>
    </div>

    <!-- Manual Stop Button - Always visible during extraction -->
    <button
      v-if="!store.isExtracting && store.isValidFollowersPage && !store.hasStopped"
      @click="handleStop"
      class="btn btn-outline btn-error"
      title="Force stop any ongoing background extraction"
    >
      <StopCircle class="h-5 w-5" />
      Stop
    </button>
  </div>
</template>
