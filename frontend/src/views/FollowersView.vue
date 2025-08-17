<script setup>
import { onMounted, onUnmounted } from 'vue'
import { useFollowersStore } from '../stores/followersStore'
import FollowersListButton from '../components/FollowersListButton.vue'
import FollowersResults from '../components/FollowersResults.vue'

const store = useFollowersStore()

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

  // Try to load any previously saved followers
  store.loadFollowersFromLocalStorage()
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
        Collect follower data and bios from any Twitter account for targeted outreach and analysis
      </p>
    </div>

    <!-- Extension Status -->
    <div v-if="!store.isExtensionActive" class="alert alert-warning">
      <span>Please activate the TweetXpert extension</span>
    </div>

    <!-- URL Validation -->
    <div v-if="!store.isValidFollowersPage" class="alert alert-info">
      <span>Navigate to a Twitter profile's followers page to extract followers</span>
    </div>

    <!-- Extraction Interface -->
    <div class="space-y-4">
      <div class="flex justify-center">
        <FollowersListButton />
      </div>

      <FollowersResults />
    </div>
  </div>
</template>
