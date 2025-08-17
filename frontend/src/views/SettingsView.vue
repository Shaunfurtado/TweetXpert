<script setup>
import { onMounted, ref } from 'vue'
import { useAuthStore } from '../stores/auth'
import { Coins, RefreshCw, AlertTriangle } from 'lucide-vue-next'

const authStore = useAuthStore()
const loading = ref(false)
const lastUpdated = ref(new Date())
const error = ref('')

onMounted(async () => {
  await refreshCredits()
})

async function refreshCredits() {
  try {
    loading.value = true
    error.value = ''
    await authStore.fetchCredits()
    lastUpdated.value = new Date()
  } catch (err) {
    error.value = 'Failed to refresh credits. Please try again.'
    console.error('Error refreshing credits:', err)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="container mx-auto p-0 space-y-4">
    <div class="text-center space-y-1">
      <h1 class="text-xl font-bold text-primary">Settings</h1>
      <p class="text-sm opacity-80">
        Configure your TweetXpert extension settings
      </p>
    </div>

    <!-- Credit Balance Card -->
    <div class="card bg-base-200 shadow-sm">
      <div class="card-body p-4">
        <h2 class="card-title text-md flex justify-between items-center">
          <span class="flex items-center gap-2">
            <Coins class="h-5 w-5 text-primary" />
            Credit Balance
          </span>
          <button
            @click="refreshCredits"
            class="btn btn-sm btn-circle"
            :class="{ 'loading': loading }">
            <RefreshCw v-if="!loading" class="h-4 w-4" />
          </button>
        </h2>

        <div v-if="error" class="alert alert-error text-sm mb-2">
          <AlertTriangle class="h-4 w-4" />
          <span>{{ error }}</span>
        </div>

        <div class="flex justify-between items-center">
          <div class="stats shadow">
            <div class="stat">
              <div class="stat-title">Available Credits</div>
              <div class="stat-value text-primary">{{ authStore.credits }}</div>
              <div class="stat-desc">Last updated: {{ lastUpdated.toLocaleTimeString() }}</div>
            </div>
          </div>
        </div>

        <div class="text-xs mt-4 opacity-70">
          <p>Credits are used for generating tweets, threads, and analyzing profiles.</p>
          <ul class="mt-1 list-disc list-inside">
            <li>Tweet generation: 10 credits</li>
            <li>Thread generation: 25 credits</li>
            <li>Profile analysis: 15 credits</li>
            <li>Integrated analysis: 30 credits</li>
          </ul>
        </div>
      </div>
    </div>

    <!-- About Card -->
    <div class="card bg-base-200 shadow-sm">
      <div class="card-body p-4">
        <h2 class="card-title text-md">About</h2>
        <p class="text-sm">TweetXpert v1.0.0</p>
        <p class="text-xs opacity-70">© 2025 TweetXpert</p>
      </div>
    </div>
  </div>
</template>
