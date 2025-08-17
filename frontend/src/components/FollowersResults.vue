<script setup>
import { ref, computed } from 'vue'
import { useFollowersStore } from '../stores/followersStore'
import { Trash2 } from 'lucide-vue-next'

const store = useFollowersStore()
const currentPage = ref(1)
const itemsPerPage = 10

const paginatedFollowers = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage
  const end = start + itemsPerPage
  return store.extractedFollowers.slice(start, end)
})

const totalPages = computed(() => {
  return Math.ceil(store.extractedFollowers.length / itemsPerPage)
})

const handleClear = () => {
  store.clearFollowers()
  currentPage.value = 1
}

const nextPage = () => {
  if (currentPage.value < totalPages.value) {
    currentPage.value++
  }
}

const prevPage = () => {
  if (currentPage.value > 1) {
    currentPage.value--
  }
}
</script>

<template>
  <div v-if="store.error" class="alert alert-error mb-6">
    <span>{{ store.error }}</span>
  </div>

  <div v-else-if="store.extractedFollowers.length > 0" class="space-y-4">
    <!-- Followers Count and Clear Button -->
    <div class="flex justify-between items-center">
      <div class="text-sm opacity-80">
        {{ store.extractedFollowers.length }} followers extracted
      </div>
      <button @click="handleClear" class="btn btn-sm btn-ghost text-error">
        <Trash2 class="w-4 h-4 mr-1" />
        Clear
      </button>
    </div>

    <!-- Followers Table -->
    <div class="overflow-x-auto">
      <table class="table table-compact w-full">
        <thead>
          <tr>
            <th>Profile</th>
            <th>Name</th>
            <th>Username</th>
            <th class="hidden sm:table-cell">Bio</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="follower in paginatedFollowers" :key="follower.id" class="hover">
            <td>
              <img
                :src="follower.profileImage"
                :alt="follower.name"
                class="w-8 h-8 rounded-full"
              />
            </td>
            <td>{{ follower.name }}</td>
            <td>
              <a
                :href="`https://x.com${follower.profileLink}`"
                target="_blank"
                class="text-primary hover:underline"
              >
                @{{ follower.username }}
              </a>
            </td>
            <td class="hidden sm:table-cell max-w-xs truncate">{{ follower.bio }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Pagination -->
    <div v-if="totalPages > 1" class="flex justify-center space-x-2">
      <button
        @click="prevPage"
        :disabled="currentPage === 1"
        class="btn btn-sm btn-ghost"
      >
        Previous
      </button>
      <span class="flex items-center text-sm">
        {{ currentPage }} / {{ totalPages }}
      </span>
      <button
        @click="nextPage"
        :disabled="currentPage === totalPages"
        class="btn btn-sm btn-ghost"
      >
        Next
      </button>
    </div>

    <!-- Raw Data (for debugging) -->
    <div class="card card-compact bg-base-200">
      <div class="card-body">
        <details>
          <summary class="text-xs font-medium opacity-70 cursor-pointer hover:opacity-90">Raw Extracted Data</summary>
          <pre class="text-xs opacity-60 overflow-auto mt-2 max-h-40">{{ JSON.stringify(store.extractedFollowers, null, 2) }}</pre>
        </details>
      </div>
    </div>
  </div>
</template>
