<script setup>
import { useProfileStore } from '../stores/profileStore'

const store = useProfileStore()
</script>

<template>
  <div v-if="store.error" class="alert alert-error mb-6">
    <span>{{ store.error }}</span>
  </div>

  <div v-else-if="store.analysisResult" class="space-y-6">
    <!-- Profile Summary -->
    <div class="card card-compact bg-base-100 shadow">
      <div class="card-body">
        <div class="mb-3">
          <h2 class="card-title text-primary">{{ store.analysisResult.name }}</h2>
          <p class="text-sm opacity-80 mt-1">Profile Analysis</p>
        </div>

        <!-- Tweeting Style Section -->
        <div class="divider-horizontal pb-3">
          <h3 class="text-sm font-medium text-primary mb-2">Tweeting Style</h3>
          <div class="space-y-3">
            <div class="text-sm">
              <span class="font-medium">Primary Style:</span>
              <p class="mt-1 opacity-80">{{ store.analysisResult.tweeting_style.primary_style }}</p>
            </div>
            <div>
              <span class="text-sm font-medium">Voice Characteristics:</span>
              <div class="flex flex-wrap gap-2 mt-1">
                <span v-for="char in store.analysisResult.tweeting_style.voice_characteristics"
                      :key="char"
                      class="badge badge-outline">
                  {{ char }}
                </span>
              </div>
            </div>
            <div class="text-sm">
              <span class="font-medium">Sentiment Profile:</span>
              <p class="mt-1 opacity-80">{{ store.analysisResult.tweeting_style.sentiment_profile }}</p>
            </div>
          </div>
        </div>

        <!-- Linguistic Patterns Section -->
        <div class="divider-horizontal pb-3">
          <h3 class="text-sm font-medium text-primary mb-2">Linguistic Patterns</h3>
          <div class="space-y-3">
            <div>
              <span class="text-sm font-medium">Core Keywords:</span>
              <div class="flex flex-wrap gap-2 mt-1">
                <span v-for="keyword in store.analysisResult.linguistic_patterns.core_keywords"
                      :key="keyword"
                      class="badge badge-primary badge-outline">
                  {{ keyword }}
                </span>
              </div>
            </div>
            <div v-if="store.analysisResult.linguistic_patterns.signature_hashtags.length">
              <span class="text-sm font-medium">Signature Hashtags:</span>
              <div class="flex flex-wrap gap-2 mt-1">
                <span v-for="hashtag in store.analysisResult.linguistic_patterns.signature_hashtags"
                      :key="hashtag"
                      class="badge badge-secondary">
                  #{{ hashtag }}
                </span>
              </div>
            </div>
            <div>
              <span class="text-sm font-medium">Catchphrases:</span>
              <ul class="list-disc list-inside mt-1 text-sm opacity-80">
                <li v-for="phrase in store.analysisResult.linguistic_patterns.catchphrases"
                    :key="phrase">
                  {{ phrase }}
                </li>
              </ul>
            </div>
            <div>
              <span class="text-sm font-medium">Hook Structures:</span>
              <ul class="list-disc list-inside mt-1 text-sm opacity-80">
                <li v-for="hook in store.analysisResult.linguistic_patterns.hook_structures"
                    :key="hook">
                  {{ hook }}
                </li>
              </ul>
            </div>
          </div>
        </div>

        <!-- Content Strategy Section -->
        <div class="divider-horizontal pb-3">
          <h3 class="text-sm font-medium text-primary mb-2">Content Strategy</h3>
          <div class="space-y-3">
            <div>
              <span class="text-sm font-medium">Primary Themes:</span>
              <ul class="list-disc list-inside mt-1 text-sm opacity-80">
                <li v-for="theme in store.analysisResult.content_strategy.primary_themes"
                    :key="theme">
                  {{ theme }}
                </li>
              </ul>
            </div>
            <div>
              <span class="text-sm font-medium">High Engagement Content:</span>
              <ul class="list-disc list-inside mt-1 text-sm opacity-80">
                <li v-for="content in store.analysisResult.content_strategy.high_engagement_content"
                    :key="content">
                  {{ content }}
                </li>
              </ul>
            </div>
            <div>
              <span class="text-sm font-medium">Posting Patterns:</span>
              <ul class="list-disc list-inside mt-1 text-sm opacity-80">
                <li v-for="pattern in store.analysisResult.content_strategy.posting_patterns"
                    :key="pattern">
                  {{ pattern }}
                </li>
              </ul>
            </div>
          </div>
        </div>

        <!-- Audience Targeting Section -->
        <div class="divider-horizontal pb-3 last:pb-0">
          <h3 class="text-sm font-medium text-primary mb-2">Audience Targeting</h3>
          <div class="space-y-3">
            <div>
              <span class="text-sm font-medium">Target Audience:</span>
              <ul class="list-disc list-inside mt-1 text-sm opacity-80">
                <li v-for="audience in store.analysisResult.audience_targeting.target_audience"
                    :key="audience">
                  {{ audience }}
                </li>
              </ul>
            </div>
            <div>
              <span class="text-sm font-medium">Emotional Triggers:</span>
              <ul class="list-disc list-inside mt-1 text-sm opacity-80">
                <li v-for="trigger in store.analysisResult.audience_targeting.emotional_triggers"
                    :key="trigger">
                  {{ trigger }}
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Raw Data (for debugging) -->
    <div v-if="store.extractedProfile" class="card card-compact bg-base-200">
      <div class="card-body">
        <details>
          <summary class="text-xs font-medium opacity-70 cursor-pointer hover:opacity-90">Raw Extracted Data</summary>
          <pre class="text-xs opacity-60 overflow-auto mt-2 max-h-40">{{ JSON.stringify(store.extractedProfile, null, 2) }}</pre>
        </details>
      </div>
    </div>
  </div>
</template>
