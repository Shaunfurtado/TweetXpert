<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const activeTab = ref('analyze-profile')

// Set the active tab based on the current route
onMounted(() => {
  const savedTab = localStorage.getItem('activeToolsTab')
  if (savedTab) {
    activeTab.value = savedTab
  }

  // Set the initial view based on the active tab
  setRouteBasedOnTab(activeTab.value)

  // Check the current path to set the correct tab
  const currentPath = router.currentRoute.value.path
  if (currentPath.includes('analyze-user')) {
    activeTab.value = 'analyze-profile'
  } else if (currentPath.includes('followers')) {
    activeTab.value = 'extract-followers'
  } else if (currentPath.includes('integrated-workflow')) {
    activeTab.value = 'service-analyze'
  }
})

// Watch for tab changes and save to localStorage
watch(activeTab, (newTab) => {
  localStorage.setItem('activeToolsTab', newTab)
  setRouteBasedOnTab(newTab)
})

const setRouteBasedOnTab = (tab) => {
  switch (tab) {
    case 'analyze-profile':
      router.push('/tools/analyze-profile')
      break
    case 'extract-followers':
      router.push('/tools/extract-followers')
      break
    case 'service-analyze':
      router.push('/tools/service-analyze')
      break
  }
}
</script>

<template>
  <div class="container mx-auto p-0 space-y-1">
    <!-- Tool Status Indicator -->
    <div class="flex justify-center">
      <div class="tabs tabs-boxed rounded-full bg-base-200 inline-flex">
        <input
          type="radio"
          name="tools_tabs"
          class="tab rounded-full"
          :checked="activeTab === 'analyze-profile'"
          @change="activeTab = 'analyze-profile'"
          aria-label="Analyze"
          :class="{
            'tab-active bg-primary text-primary-content rounded-full': activeTab === 'analyze-profile',
            'tab-ghost hover:tab-active hover:bg-primary/20 rounded-full': activeTab !== 'analyze-profile',
          }"
        />
      <input
        type="radio"
        name="tools_tabs"
        class="tab rounded-full"
        :checked="activeTab === 'extract-followers'"
        @change="activeTab = 'extract-followers'"
        aria-label="Extract"
        :class="{
          'tab-active bg-primary text-primary-content rounded-full': activeTab === 'extract-followers',
          'tab-ghost hover:tab-active hover:bg-primary/20 rounded-full': activeTab !== 'extract-followers',
        }"
      />
      <input
        type="radio"
        name="tools_tabs"
        class="tab rounded-full"
        :checked="activeTab === 'service-analyze'"
        @change="activeTab = 'service-analyze'"
        aria-label="Match"
        :class="{
          'tab-active bg-primary text-primary-content rounded-full': activeTab === 'service-analyze',
          'tab-ghost hover:tab-active hover:bg-primary/20 rounded-full': activeTab !== 'service-analyze',
        }"
      />
    </div>
    </div>

    <!-- Tab Content -->
    <RouterView />
  </div>
</template>
