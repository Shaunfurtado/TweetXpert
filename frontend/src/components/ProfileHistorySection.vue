<script setup>
import { ref } from 'vue'
import { User, ChevronDown, Trash2 } from 'lucide-vue-next'

const props = defineProps({
  profiles: {
    type: Array,
    required: true,
  },
})

const emit = defineEmits(['deleteProfile'])

// Track which profiles are expanded
const expandedProfiles = ref({})

const toggleExpand = (profileId) => {
  expandedProfiles.value[profileId] = !expandedProfiles.value[profileId]
}

const handleDelete = (profileId) => {
  emit('deleteProfile', profileId)
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleString(undefined, {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// Function to get a preview of profile data
const getProfilePreview = (profile) => {
  if (profile.name) {
    return profile.name
  }
  return 'Unnamed Profile'
}
</script>

<template>
  <section v-if="profiles.length > 0" class="container p-2">
    <h2 class="text-lg font-bold text-primary flex items-center gap-2 mb-2">
      Analyzed Profiles
    </h2>
    <div class="space-y-2">
      <div
        v-for="profile in profiles"
        :key="profile.id"
        class="border-b border-base-200 last:border-b-0 pb-2"
      >
        <!-- Profile Header -->
        <div
          @click="toggleExpand(profile.id)"
          class="py-2 px-2 cursor-pointer hover:bg-base-200/50 rounded transition-colors duration-200"
        >
          <div class="flex justify-between items-start mb-1">
              <div class="flex items-center gap-2">
                <h3 class="font-medium text-base">{{ profile.name }}</h3>
              </div>
              <div class="flex items-center gap-2">
            <button
                  v-if="expandedProfiles[profile.id]"
                  @click.stop="handleDelete(profile.id)"
                  class="btn btn-ghost btn-xs hover:btn-error"
                  title="Delete Profile"
                >
                  <Trash2 class="w-3 h-3" />
                </button>
            <ChevronDown
              class="w-4 h-4 text-primary transition-transform duration-200"
              :class="{ 'transform rotate-180': expandedProfiles[profile.id] }"
            />
          </div>
          </div>
          <!-- Preview when collapsed -->
          <div v-if="!expandedProfiles[profile.id] && profile.profile_data" class="mt-1">
            <span class="badge badge-sm">
              {{ Object.keys(profile.profile_data).length }} data points
            </span>
          </div>
        </div>

        <!-- Expanded Content -->
        <div v-if="expandedProfiles[profile.id]" class="mt-2 px-2">
          <div class="space-y-6">
            <!-- Tweeting Style Section -->
            <div v-if="profile.profile_data?.tweeting_style" class="divider-horizontal pb-3">
              <h3 class="text-sm font-medium text-primary mb-2">Tweeting Style</h3>
              <div class="space-y-3">
                <div class="text-sm">
                  <span class="font-medium">Primary Style:</span>
                  <p class="mt-1 opacity-80">{{ profile.profile_data.tweeting_style.primary_style }}</p>
                </div>
                <div>
                  <span class="text-sm font-medium">Voice Characteristics:</span>
                  <div class="flex flex-wrap gap-2 mt-1">
                    <span v-for="char in profile.profile_data.tweeting_style.voice_characteristics"
                          :key="char"
                          class="badge badge-outline">
                      {{ char }}
                    </span>
                  </div>
                </div>
                <div class="text-sm">
                  <span class="font-medium">Sentiment Profile:</span>
                  <p class="mt-1 opacity-80">{{ profile.profile_data.tweeting_style.sentiment_profile }}</p>
                </div>
              </div>
            </div>

            <!-- Linguistic Patterns Section -->
            <div v-if="profile.profile_data?.linguistic_patterns" class="divider-horizontal pb-3">
              <h3 class="text-sm font-medium text-primary mb-2">Linguistic Patterns</h3>
              <div class="space-y-3">
                <div>
                  <span class="text-sm font-medium">Core Keywords:</span>
                  <div class="flex flex-wrap gap-2 mt-1">
                    <span v-for="keyword in profile.profile_data.linguistic_patterns.core_keywords"
                          :key="keyword"
                          class="badge badge-primary badge-outline">
                      {{ keyword }}
                    </span>
                  </div>
                </div>
                <div v-if="profile.profile_data.linguistic_patterns.signature_hashtags?.length">
                  <span class="text-sm font-medium">Signature Hashtags:</span>
                  <div class="flex flex-wrap gap-2 mt-1">
                    <span v-for="hashtag in profile.profile_data.linguistic_patterns.signature_hashtags"
                          :key="hashtag"
                          class="badge badge-secondary">
                      #{{ hashtag }}
                    </span>
                  </div>
                </div>
                <div>
                  <span class="text-sm font-medium">Catchphrases:</span>
                  <ul class="list-disc list-inside mt-1 text-sm opacity-80">
                    <li v-for="phrase in profile.profile_data.linguistic_patterns.catchphrases"
                        :key="phrase">
                      {{ phrase }}
                    </li>
                  </ul>
                </div>
                <div>
                  <span class="text-sm font-medium">Hook Structures:</span>
                  <ul class="list-disc list-inside mt-1 text-sm opacity-80">
                    <li v-for="hook in profile.profile_data.linguistic_patterns.hook_structures"
                        :key="hook">
                      {{ hook }}
                    </li>
                  </ul>
                </div>
              </div>
            </div>

            <!-- Content Strategy Section -->
            <div v-if="profile.profile_data?.content_strategy" class="divider-horizontal pb-3">
              <h3 class="text-sm font-medium text-primary mb-2">Content Strategy</h3>
              <div class="space-y-3">
                <div>
                  <span class="text-sm font-medium">Primary Themes:</span>
                  <ul class="list-disc list-inside mt-1 text-sm opacity-80">
                    <li v-for="theme in profile.profile_data.content_strategy.primary_themes"
                        :key="theme">
                      {{ theme }}
                    </li>
                  </ul>
                </div>
                <div>
                  <span class="text-sm font-medium">High Engagement Content:</span>
                  <ul class="list-disc list-inside mt-1 text-sm opacity-80">
                    <li v-for="content in profile.profile_data.content_strategy.high_engagement_content"
                        :key="content">
                      {{ content }}
                    </li>
                  </ul>
                </div>
                <div>
                  <span class="text-sm font-medium">Posting Patterns:</span>
                  <ul class="list-disc list-inside mt-1 text-sm opacity-80">
                    <li v-for="pattern in profile.profile_data.content_strategy.posting_patterns"
                        :key="pattern">
                      {{ pattern }}
                    </li>
                  </ul>
                </div>
              </div>
            </div>

            <!-- Audience Targeting Section -->
            <div v-if="profile.profile_data?.audience_targeting" class="divider-horizontal pb-3 last:pb-0">
              <h3 class="text-sm font-medium text-primary mb-2">Audience Targeting</h3>
              <div class="space-y-3">
                <div>
                  <span class="text-sm font-medium">Target Audience:</span>
                  <ul class="list-disc list-inside mt-1 text-sm opacity-80">
                    <li v-for="audience in profile.profile_data.audience_targeting.target_audience"
                        :key="audience">
                      {{ audience }}
                    </li>
                  </ul>
                </div>
                <div>
                  <span class="text-sm font-medium">Emotional Triggers:</span>
                  <ul class="list-disc list-inside mt-1 text-sm opacity-80">
                    <li v-for="trigger in profile.profile_data.audience_targeting.emotional_triggers"
                        :key="trigger">
                      {{ trigger }}
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>
