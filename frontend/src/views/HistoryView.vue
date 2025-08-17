<script setup>
import { ref, onMounted, watch } from 'vue'
import { Inbox } from 'lucide-vue-next'
import TweetHistorySection from '../components/TweetHistorySection.vue'
import ThreadHistorySection from '../components/ThreadHistorySection.vue'
import ProfileHistorySection from '../components/ProfileHistorySection.vue'
import { api } from '../services/api'

const tweets = ref([])
const threads = ref([])
const profiles = ref([])
const isLoading = ref(true)
const error = ref(null)
const activeTab = ref('tweets')

// Load the active tab state from localStorage on component mount
onMounted(() => {
  const savedTab = localStorage.getItem('activeHistoryTab')
  if (savedTab) {
    activeTab.value = savedTab
  }
  fetchContentHistory()
})

// Watch for tab changes and save to localStorage
watch(activeTab, (newTab) => {
  localStorage.setItem('activeHistoryTab', newTab)
})

const fetchContentHistory = async () => {
  try {
    const [contentData, profilesData] = await Promise.all([
      api.getContentHistory(),
      api.getProfileAnalyses()
    ])

    if (contentData.success) {
      tweets.value = contentData.data.tweets
      threads.value = contentData.data.threads
    } else {
      throw new Error(contentData.error || 'Failed to fetch content history')
    }

    if (profilesData.success) {
      profiles.value = profilesData.analyses
    } else {
      throw new Error(profilesData.error || 'Failed to fetch profile analyses')
    }
  } catch (error) {
    console.error('Error fetching data:', error)
    error.value = error.message
  } finally {
    isLoading.value = false
  }
}

const handleDeleteProfile = async (profileId) => {
  try {
    const data = await api.deleteProfileAnalysis(profileId)

    if (data.success) {
      profiles.value = profiles.value.filter(profile => profile.id !== profileId)
    } else {
      throw new Error(data.error || 'Failed to delete profile')
    }
  } catch (error) {
    console.error('Error deleting profile:', error)
    error.value = error.message
  }
}

onMounted(() => {
  fetchContentHistory()
})
</script>

<template>
  <div class="container mx-auto p-0 space-y-1">
    <!-- Loading State -->
    <div v-if="isLoading" class="text-center py-6">
      <div class="loading loading-spinner loading-lg text-primary"></div>
      <p class="mt-4 text-base-content font-medium">Loading content history...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="alert alert-error">
      <p class="font-medium">{{ error }}</p>
    </div>

    <!-- Content Display -->
    <div v-else class="space-y-2">
      <!-- Tab Navigation -->
      <div class="flex justify-center">
        <div class="tabs tabs-boxed rounded-full bg-base-200 inline-flex">
          <input
            type="radio"
            name="content_tabs"
            class="tab rounded-full"
            :checked="activeTab === 'tweets'"
            @change="activeTab = 'tweets'"
            aria-label="Tweets"
            :class="{
              'tab-active bg-primary text-primary-content rounded-full': activeTab === 'tweets',
              'tab-ghost hover:tab-active hover:bg-primary/20 rounded-full': activeTab !== 'tweets'
            }"
          />
          <input
            type="radio"
            name="content_tabs"
            class="tab rounded-full"
            :checked="activeTab === 'threads'"
            @change="activeTab = 'threads'"
            aria-label="Threads"
            :class="{
              'tab-active bg-primary text-primary-content rounded-full': activeTab === 'threads',
              'tab-ghost hover:tab-active hover:bg-primary/20 rounded-full': activeTab !== 'threads'
            }"
          />
          <input
            type="radio"
            name="content_tabs"
            class="tab rounded-full"
            :checked="activeTab === 'profiles'"
            @change="activeTab = 'profiles'"
            aria-label="Profiles"
            :class="{
              'tab-active bg-primary text-primary-content rounded-full': activeTab === 'profiles',
              'tab-ghost hover:tab-active hover:bg-primary/20 rounded-full': activeTab !== 'profiles'
            }"
          />
        </div>
      </div>

      <div class="divider-vertical space-y-4">
        <div class="rounded-box"></div>

        <!-- Tweet History Section -->
        <TweetHistorySection v-if="activeTab === 'tweets'" :tweets="tweets" />

        <!-- Thread History Section -->
        <ThreadHistorySection v-if="activeTab === 'threads'" :threads="threads" />

        <!-- Profile History Section -->
        <ProfileHistorySection
          v-if="activeTab === 'profiles'"
          :profiles="profiles"
          @deleteProfile="handleDeleteProfile"
        />

        <!-- Empty State -->
        <div
          v-if="(activeTab === 'tweets' && tweets.length === 0) ||
                  (activeTab === 'threads' && threads.length === 0) ||
                  (activeTab === 'profiles' && profiles.length === 0)"
          class="card bg-base-200 p-12 text-center"
        >
          <Inbox class="icon icon-lg text-base-content opacity-40 mx-auto mb-4" />
          <h3 class="text-lg font-bold mb-2">No Content History</h3>
          <p class="text-base-content opacity-60">Start generating tweets and threads to see them here.</p>
        </div>
      </div>
    </div>
  </div>
</template>
