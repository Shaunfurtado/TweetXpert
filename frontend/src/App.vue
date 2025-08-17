<script setup>
import { RouterLink, RouterView, useRouter } from 'vue-router'
import { ref, onMounted, watch } from 'vue'
import { Sun, Moon, UserPen, LogOut } from 'lucide-vue-next'
import { useContentStore } from './stores/content'
import { useAuthStore } from './stores/auth'

const contentStore = useContentStore()
const authStore = useAuthStore()
const router = useRouter()
const isDarkTheme = ref(false)
const activeTab = ref('home')
const isUserMenuOpen = ref(false)

onMounted(async () => {
  try {
    // Initialize content store first
    contentStore.initializeStore()

    // Check authentication status immediately
    await authStore.checkAuth()

    // Route handling - force navigation based on auth status
    if (!authStore.isAuthenticated) {
      router.replace('/login')
    } else {
      // Ensure profile data is loaded first
      await router.push('/profile')
      // Then redirect to home or intended route
      if (router.currentRoute.value.path === '/profile') {
        router.replace('/')
      }
    }
  } catch (error) {
    // If auth check fails, redirect to login
    router.replace('/login')
  }

  // Initialize theme from localStorage or default to caramellatte
  const savedTheme = localStorage.getItem('theme') || 'caramellatte'
  isDarkTheme.value = savedTheme === 'halloween'
  document.documentElement.setAttribute('data-theme', savedTheme)

  // Set active tab based on current route
  updateActiveTab(router.currentRoute.value.path)
})

const toggleTheme = () => {
  isDarkTheme.value = !isDarkTheme.value
  const newTheme = isDarkTheme.value ? 'halloween' : 'caramellatte'
  document.documentElement.setAttribute('data-theme', newTheme)
  localStorage.setItem('theme', newTheme)
}

// Watch for route changes and save to localStorage
watch(
  () => router.currentRoute.value.path,
  (newPath) => {
    localStorage.setItem('lastRoute', newPath)
    updateActiveTab(newPath)
  },
)

// Toggle user dropdown menu
const toggleUserMenu = () => {
  isUserMenuOpen.value = !isUserMenuOpen.value
}

// Update active tab based on route
const updateActiveTab = (path) => {
  if (
    path.startsWith('/tools') ||
    path.startsWith('/analyze-user') ||
    path.startsWith('/followers') ||
    path.startsWith('/integrated-workflow')
  ) {
    activeTab.value = 'tools'
  } else if (path.startsWith('/history')) {
    activeTab.value = 'history'
  } else if (path.startsWith('/profile') || path.startsWith('/settings')) {
    // Keep the current tab active when viewing profile or settings
  } else {
    activeTab.value = 'home'
  }
}

// Navigate to tab
const navigateToTab = (tab) => {
  activeTab.value = tab
  switch (tab) {
    case 'home':
      router.push('/')
      break
    case 'tools':
      router.push('/tools')
      break
    case 'history':
      router.push('/history')
      break
  }
}

// Logout function
const logout = async () => {
  await authStore.logout()
  isUserMenuOpen.value = false
  router.push('/login')
}
</script>

<template>
  <div
    class="w-[380px] h-[500px] bg-base-100 text-base-content rounded-2xl shadow-lg border border-primary p-4 overflow-hidden"
  >
    <div
      class="h-full overflow-y-auto scrollbar-thin hover:scrollbar-thumb-primary/60 scrollbar-track-base-200"
    >
      <!-- Top Navigation Bar -->
      <header class="flex items-center justify-between">
        <RouterLink to="/" class="text-lg font-bold text-primary"> TweetXpert </RouterLink>

        <div class="flex items-center gap-2">
          <!-- Theme Toggle -->
          <label class="swap swap-rotate">
            <input
              type="checkbox"
              class="theme-controller"
              :checked="isDarkTheme"
              @change="toggleTheme"
            />
            <Sun class="swap-off w-5 h-5" />
            <Moon class="swap-on w-5 h-5" />
          </label>

          <!-- User Avatar Dropdown -->
          <div class="dropdown dropdown-end">
            <button
              tabindex="0"
              @click="toggleUserMenu"
              class="btn btn-ghost btn-circle avatar bg-primary-content"
            >
              <div class="w-8 rounded-full bg-primary/20 overflow-hidden">
                <div
                  v-if="contentStore.profile.avatar_code"
                  v-html="contentStore.profile.avatar_code"
                ></div>
                <div v-else class="w-full h-full flex items-center justify-center text-primary/40">
                  <UserPen class="w-8 h-8" />
                </div>
              </div>
            </button>
            <ul
              tabindex="0"
              class="dropdown-content menu menu-sm bg-base-100 rounded-box z-[1] w-40 shadow-lg mt-2 border border-base-200"
            >
              <li v-if="authStore.isAuthenticated">
                <RouterLink to="/profile" @click="isUserMenuOpen = false"> Profile </RouterLink>
              </li>
              <li v-if="authStore.isAuthenticated">
                <RouterLink to="/settings" @click="isUserMenuOpen = false"> Settings </RouterLink>
              </li>
              <li v-if="authStore.isAuthenticated">
                <a href="#" @click.prevent="logout" class="flex items-center">
                  <LogOut class="w-4 h-4 mr-2" />
                  Logout
                </a>
              </li>
              <li v-if="!authStore.isAuthenticated">
                <RouterLink to="/login" @click="isUserMenuOpen = false"> Login </RouterLink>
              </li>
              <li v-if="!authStore.isAuthenticated">
                <RouterLink to="/register" @click="isUserMenuOpen = false"> Register </RouterLink>
              </li>
            </ul>
          </div>
        </div>
      </header>

      <!-- Primary Navigation Tabs -->
      <div class="tabs tabs-boxed bg-base-200 mt-4 w-full grid grid-cols-3 rounded-2xl">
        <input
          type="radio"
          name="main_tabs"
          class="tab w-full"
          :checked="activeTab === 'home'"
          @change="navigateToTab('home')"
          aria-label="Home"
          :class="{
            'tab-active bg-primary text-primary-content rounded-2xl': activeTab === 'home',
            'tab-ghost hover:tab-active hover:bg-primary/20 rounded-2xl': activeTab !== 'home',
          }"
        />
        <input
          type="radio"
          name="main_tabs"
          class="tab w-full"
          :checked="activeTab === 'tools'"
          @change="navigateToTab('tools')"
          aria-label="Explore"
          :class="{
            'tab-active bg-primary text-primary-content rounded-2xl': activeTab === 'tools',
            'tab-ghost hover:tab-active hover:bg-primary/20 rounded-2xl': activeTab !== 'tools',
          }"
        />
        <input
          type="radio"
          name="main_tabs"
          class="tab w-full"
          :checked="activeTab === 'history'"
          @change="navigateToTab('history')"
          aria-label="History"
          :class="{
            'tab-active bg-primary text-primary-content rounded-2xl': activeTab === 'history',
            'tab-ghost hover:tab-active hover:bg-primary/20 rounded-2xl': activeTab !== 'history',
          }"
        />
      </div>

      <!-- Main Content -->
      <main class="mt-4">
        <RouterView />
      </main>
    </div>
  </div>
</template>
