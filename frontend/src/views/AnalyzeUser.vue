<script setup>
import { onMounted, onUnmounted } from 'vue'
import { useProfileStore } from '../stores/profileStore'
import AnalyzeProfileButton from '../components/AnalyzeProfileButton.vue'
import ProfileResults from '../components/ProfileResults.vue'

const store = useProfileStore()

// Define updateCurrentUrl outside onMounted for proper scope access
const updateCurrentUrl = () => {
  store.updateUrl(window.location.href)
}

// Check extension status on mount
onMounted(async () => {
  await store.checkExtension()

  // Initial URL check
  updateCurrentUrl()

  // Watch for URL changes
  window.addEventListener('popstate', updateCurrentUrl)
  store.reset()
})

// Cleanup event listener
onUnmounted(() => {
  window.removeEventListener('popstate', updateCurrentUrl)
})
</script>

<template>
  <div class="container mx-auto p-4 space-y-4">
    <div class="text-center space-y-1">
      <p class="text-sm opacity-80">
        Discover a Twitter user's personality from their profile and posts to create content in their unique tone
      </p>
    </div>

    <!-- Extension Status -->
    <div v-if="!store.isExtensionActive" class="alert alert-warning">
      <span>Please activate the TweetXpert extension</span>
    </div>

    <!-- URL Validation -->
    <div v-if="!store.isValidProfile" class="alert alert-info">
      <span>Navigate to a Valid Twitter profile to Analyze</span>
    </div>

    <!-- Analysis Interface -->
    <div class="space-y-4">
      <div class="flex justify-center">
        <AnalyzeProfileButton />
      </div>

      <ProfileResults />
    </div>
  </div>
</template>

