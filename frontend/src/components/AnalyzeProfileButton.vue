<script setup>
import { useProfileStore } from '../stores/profileStore'
import { Loader } from 'lucide-vue-next'

const store = useProfileStore()

const handleAnalyze = async () => {
  await store.extractProfile()
}
</script>

<template>
  <button
    @click="handleAnalyze"
    :disabled="!store.canAnalyze"
    class="btn btn-primary w-full normal-case transition-transform hover:-translate-y-1 active:translate-y-1 disabled:hover:translate-y-0"
  >
    <Loader
      v-if="store.isAnalyzing"
      class="animate-spin -ml-1 mr-3 h-5 w-5 text-white"
    />
    {{ store.isAnalyzing ? 'Analyzing...' : 'Analyze Profile' }}
  </button>
</template>
