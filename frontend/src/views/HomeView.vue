<script setup>
import { ref, onMounted, watch } from 'vue'
import TweetContent from '../components/TweetContent.vue'
import ThreadContent from '../components/ThreadContent.vue'

const activeTab = ref('tweet')

// Load the active tab state from localStorage on component mount
onMounted(() => {
  // Force immediate tab initialization
  activeTab.value = localStorage.getItem('activeHomeTab') || 'tweet'

  // Ensure components are mounted with a slight delay
  setTimeout(() => {
    if (activeTab.value === 'tweet') {
      activeTab.value = 'thread'
      setTimeout(() => {
        activeTab.value = 'tweet'
      }, 50)
    } else {
      activeTab.value = 'tweet'
      setTimeout(() => {
        activeTab.value = 'thread'
      }, 50)
    }
  }, 0)
})

// Watch for tab changes and save to localStorage
watch(activeTab, (newTab) => {
  localStorage.setItem('activeHomeTab', newTab)
})
</script>

<template>
  <div class="container mx-auto p-0 space-y-1">
    <!--<div class="text-center space-y-2">
      <h1 class="text-2xl font-bold text-gray-900 tracking-tight">TweetXpert</h1>
      <p class="text-gray-600 font-medium">Grow your X profile with AI Powered content creation</p>
    </div>-->

    <!-- Tab Navigation -->
    <div class="flex justify-center">
      <div class="tabs tabs-boxed rounded-full bg-base-200 inline-flex">
        <input
          type="radio"
          name="content_tabs"
          class="tab rounded-full"
          :checked="activeTab === 'tweet'"
          @change="activeTab = 'tweet'"
          aria-label="Tweet"
          :class="{
            'tab-active bg-primary text-primary-content rounded-full': activeTab === 'tweet',
            'tab-ghost hover:tab-active hover:bg-primary/20 rounded-full': activeTab !== 'tweet',
          }"
        />
        <input
          type="radio"
          name="content_tabs"
          class="tab rounded-full"
          :checked="activeTab === 'thread'"
          @change="activeTab = 'thread'"
          aria-label="Thread"
          :class="{
            'tab-active bg-primary text-primary-content rounded-full': activeTab === 'thread',
            'tab-ghost hover:tab-active hover:bg-primary/20 rounded-full': activeTab !== 'thread',
          }"
        />
      </div>
    </div>

    <div class="space-y-4 transition duration-200 relative">
      <div class="absolute inset-0 rounded-box -z-10"></div>
      <TweetContent v-if="activeTab === 'tweet'" />
      <ThreadContent v-if="activeTab === 'thread'" />
    </div>
  </div>
</template>
