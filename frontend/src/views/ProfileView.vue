

<script>
import { ref, computed, onMounted } from 'vue'
import { UserPen, Save, X, Plus, RefreshCw } from 'lucide-vue-next'
import multiavatar from '@multiavatar/multiavatar/esm'
import { useContentStore } from '@/stores/content'
import { api } from '../services/api'

export default {
  components: {
    UserPen,
    Save,
    X,
    Plus,
    RefreshCw
  },
  setup() {
    const contentStore = useContentStore()
    const isEditing = ref(false)
    const profile = ref({
      twitter_username: '',
      bio: '',
      keywords: [],
      tone: 'professional',
      tweet_length_preference: 'medium',
      target_audience: '',
      hashtag_categories: {},
      engagement_goals: [],
      location: '',
      avatar_code: '',
    })

    const hashtagCategories = ref({})
    const newKeyword = ref('')
    const newTargetAudience = ref('')
    const newEngagementGoal = ref('')

    const targetAudienceArray = computed(() => {
      if (!profile.value.target_audience) return []
      return profile.value.target_audience
        .split(',')
        .map(item => item.trim())
        .filter(item => item)
    })

    const getHashtagsArray = (hashtagString) => {
      if (!hashtagString) return []
      return hashtagString
        .split(',')
        .map(tag => tag.trim())
        .filter(tag => tag)
    }

    const generateNewAvatar = () => {
      const randomHash = Math.random().toString(36).substring(2, 15)
      const avatarCode = multiavatar(randomHash)
      profile.value.avatar_code = avatarCode
      contentStore.setProfileAvatar(avatarCode)
    }

    const fetchProfile = async () => {
      try {
        const data = await api.getProfile()
        profile.value = data
        hashtagCategories.value = data.hashtag_categories || {}

        // Initialize avatar if not exists
        if (!data.avatar_code) {
          generateNewAvatar()
        } else {
          contentStore.setProfileAvatar(data.avatar_code)
        }
      } catch (error) {
        console.error('Error fetching profile:', error)
      }
    }

    const toggleEditMode = () => {
      if (isEditing.value) {
        saveAndExitEditMode()
      } else {
        isEditing.value = true
      }
    }

    const saveAndExitEditMode = async () => {
      await saveProfile()
      isEditing.value = false
    }

    const saveProfile = async () => {
      try {
        // Update target_audience from array to string before saving
        if (Array.isArray(profile.value.target_audience)) {
          profile.value.target_audience = targetAudienceArray.value.join(', ')
        }

        const profileData = {
          ...profile.value,
          hashtag_categories: hashtagCategories.value,
          avatar_code: profile.value.avatar_code // Explicitly include avatar_code
        }

        const data = await api.updateProfile(profileData)
        profile.value = data
        hashtagCategories.value = data.hashtag_categories || {}
        contentStore.setProfileAvatar(data.avatar_code) // Update store after save
      } catch (error) {
        console.error('Error saving profile:', error)
      }
    }

    const addKeyword = () => {
      if (newKeyword.value.trim()) {
        profile.value.keywords.push(newKeyword.value.trim())
        newKeyword.value = ''
      }
    }

    const removeKeyword = (index) => {
      profile.value.keywords.splice(index, 1)
    }

    const addTargetAudience = () => {
      if (newTargetAudience.value.trim()) {
        if (typeof profile.value.target_audience !== 'string') {
          profile.value.target_audience = ''
        }

        const currentAudience = profile.value.target_audience ? profile.value.target_audience + ', ' : ''
        profile.value.target_audience = currentAudience + newTargetAudience.value.trim()
        newTargetAudience.value = ''
      }
    }

    const removeTargetAudience = (index) => {
      const audiences = [...targetAudienceArray.value]
      audiences.splice(index, 1)
      profile.value.target_audience = audiences.join(', ')
    }

    const addHashtagCategory = () => {
      const newCategory = `Category ${Object.keys(hashtagCategories.value).length + 1}`
      hashtagCategories.value[newCategory] = ''
    }

    const removeHashtagCategory = (category) => {
      const newCategories = { ...hashtagCategories.value }
      delete newCategories[category]
      hashtagCategories.value = newCategories
    }

    const addEngagementGoal = () => {
      if (newEngagementGoal.value.trim()) {
        profile.value.engagement_goals.push(newEngagementGoal.value.trim())
        newEngagementGoal.value = ''
      }
    }

    const removeEngagementGoal = (index) => {
      profile.value.engagement_goals.splice(index, 1)
    }

    onMounted(() => {
      fetchProfile()
    })

    return {
      isEditing,
      profile,
      hashtagCategories,
      newKeyword,
      newTargetAudience,
      newEngagementGoal,
      targetAudienceArray,
      getHashtagsArray,
      saveProfile,
      saveAndExitEditMode,
      toggleEditMode,
      addKeyword,
      removeKeyword,
      addTargetAudience,
      removeTargetAudience,
      addHashtagCategory,
      removeHashtagCategory,
      addEngagementGoal,
      removeEngagementGoal,
      generateNewAvatar, // Add this line
    }
  },
}
</script>

<template>
  <div class="container mx-auto p-4">
    <div class="w-full relative">
      <!-- Add this section right after the header -->
      <div class="flex justify-center mb-6">
        <div class="relative">
          <div class="w-24 h-24 rounded-full overflow-hidden bg-primary/20">
            <div v-if="profile.avatar_code" v-html="profile.avatar_code"></div>
            <div v-else class="w-full h-full flex items-center justify-center text-primary/40">
              <UserPen class="w-8 h-8" />
            </div>
          </div>
          <button
            v-if="isEditing"
            @click="generateNewAvatar"
            class="btn btn-circle btn-sm btn-primary absolute bottom-0 right-0"
            title="Generate New Avatar"
          >
            <RefreshCw class="w-4 h-4" />
          </button>
        </div>
      </div>

      <!-- Rest of your existing template -->
      <div class="flex justify-between items-center mb-6">
        <h1 class="text-2xl font-bold flex items-center gap-2">
          {{ isEditing ? 'Edit Profile' : 'Profile' }}
        </h1>
        <button
          @click="toggleEditMode"
          class="btn btn-circle btn-ghost"
          :title="isEditing ? 'Save Changes' : 'Edit Profile'"
         >
          <UserPen
            v-if="!isEditing"
            class="w-5 h-5 text-primary"
          />
          <Save
            v-else
            class="w-5 h-5 text-primary"
          />
        </button>
      </div>

      <!-- View Mode -->
      <div v-if="!isEditing" class="space-y-6">
        <!-- Profile Header -->
        <div class="pb-4">
          <div class="text-lg font-bold mb-1">@{{ profile.twitter_username || 'username' }}</div>
          <div class="text-lg font-medium mb-1">{{ profile.bio || 'No bio provided' }}</div>
          <div class="text-sm text-base-content/60">{{ profile.location || 'No location provided' }}</div>
        </div>

        <!-- Keywords -->
        <div v-if="profile.keywords && profile.keywords.length > 0" class="pb-4">
          <h3 class="text-sm font-medium text-base-content/60 mb-2">Keywords</h3>
          <div class="flex flex-wrap gap-2">
            <span
              v-for="(keyword, index) in profile.keywords"
              :key="index"
              class="badge badge-primary"
            >
              {{ keyword }}
            </span>
          </div>
        </div>

        <!-- Target Audience -->
        <div v-if="targetAudienceArray.length > 0" class="pb-4">
          <h3 class="text-sm font-medium text-base-content/60 mb-2">Target Audience</h3>
          <div class="flex flex-wrap gap-2">
            <span
              v-for="(audience, index) in targetAudienceArray"
              :key="index"
              class="badge badge-success"
            >
              {{ audience }}
            </span>
          </div>
        </div>

        <!-- Hashtag Categories -->
        <div v-if="Object.keys(hashtagCategories).length > 0" class="pb-4">
          <h3 class="text-sm font-medium text-base-content/60 mb-2">Hashtags</h3>
          <div class="flex flex-wrap gap-4">
            <div v-for="(value, category) in hashtagCategories" :key="category" class="flex flex-wrap gap-2">
              <span
                v-for="(hashtag, index) in getHashtagsArray(value)"
                :key="index"
                class="badge badge-info badge-sm"
              >
                {{ hashtag }}
              </span>
            </div>
          </div>
        </div>

        <!-- Engagement Goals -->
        <div v-if="profile.engagement_goals && profile.engagement_goals.length > 0" class="pb-4">
          <h3 class="text-sm font-medium text-base-content/60 mb-2">Engagement Goals</h3>
          <div class="flex flex-wrap gap-2">
            <span
              v-for="(goal, index) in profile.engagement_goals"
              :key="index"
              class="badge badge-warning"
            >
              {{ goal }}
            </span>
          </div>
        </div>
      </div>

      <!-- Edit Mode -->
      <form v-if="isEditing" @submit.prevent="saveAndExitEditMode" class="space-y-6">
        <!-- Twitter Username -->
        <div class="form-control">
          <label class="label" for="twitter_username">
            <span class="label-text">Twitter Username</span>
          </label>
          <input
            id="twitter_username"
            type="text"
            v-model="profile.twitter_username"
            class="input input-bordered input-primary w-full"
            placeholder="Enter your Twitter username"
          />
        </div>

        <!-- Bio -->
        <div class="form-control">
          <label class="label" for="bio">
            <span class="label-text">Bio</span>
          </label>
          <textarea
            id="bio"
            v-model="profile.bio"
            rows="3"
            class="textarea textarea-bordered textarea-primary"
          ></textarea>
        </div>

        <!-- Keywords -->
        <div class="form-control">
          <label class="label" for="keywords">
            <span class="label-text">Keywords</span>
          </label>
          <div class="flex flex-wrap gap-2 mb-2">
            <div
              v-for="(keyword, index) in profile.keywords"
              :key="index"
              class="badge badge-primary gap-2"
            >
              {{ keyword }}
              <button
                type="button"
                @click="removeKeyword(index)"
                class="btn btn-ghost btn-xs"
              >
                <X class="h-3.5 w-3.5" />
              </button>
            </div>
          </div>
          <div class="join">
            <input
              id="keywords"
              type="text"
              v-model="newKeyword"
              @keyup.enter="addKeyword"
              placeholder="Add a keyword and press Enter"
              class="input input-bordered input-primary join-item w-full"
            />
            <button
              type="button"
              @click="addKeyword"
              class="btn btn-primary join-item"
            >
              <Plus class="w-5 h-5" />
            </button>
          </div>
        </div>

        <!-- Tone -->
        <div class="form-control">
          <label class="label" for="tone">
            <span class="label-text">Tone</span>
          </label>
          <select
            id="tone"
            v-model="profile.tone"
            class="select select-bordered w-full"
          >
            <option value="professional">Professional</option>
            <option value="casual">Casual</option>
            <option value="friendly">Friendly</option>
            <option value="humorous">Humorous</option>
          </select>
        </div>

        <!-- Tweet Length Preference -->
        <div class="form-control">
          <label class="label" for="tweet_length">
            <span class="label-text">Tweet Length Preference</span>
          </label>
          <select
            id="tweet_length"
            v-model="profile.tweet_length_preference"
            class="select select-bordered w-full"
          >
            <option value="short">Short (100 characters)</option>
            <option value="medium">Medium (100-200 characters)</option>
            <option value="long">Long (200+ characters)</option>
          </select>
        </div>

        <!-- Target Audience -->
        <div class="form-control">
          <label class="label" for="target_audience">
            <span class="label-text">Target Audience</span>
          </label>
          <div class="flex flex-wrap gap-2 mb-2">
            <div
              v-for="(audience, index) in targetAudienceArray"
              :key="index"
              class="badge badge-success gap-2"
            >
              {{ audience }}
              <button
                type="button"
                @click="removeTargetAudience(index)"
                class="btn btn-ghost btn-xs"
              >
                <X class="h-3.5 w-3.5" />
              </button>
            </div>
          </div>
          <div class="join">
            <input
              id="target_audience"
              type="text"
              v-model="newTargetAudience"
              @keyup.enter="addTargetAudience"
              placeholder="Add target audience and press Enter"
              class="input input-bordered input-primary join-item w-full"
            />
            <button
              type="button"
              @click="addTargetAudience"
              class="btn btn-success join-item"
            >
              <Plus class="w-5 h-5" />
            </button>
          </div>
        </div>

        <!-- Hashtag Categories -->
        <div class="form-control">
          <label class="label" for="hashtag_categories">
            <span class="label-text">Hashtag Categories</span>
          </label>
          <div class="space-y-3">
            <div
              v-for="(value, category) in hashtagCategories"
              :key="category"
              class="flex flex-col gap-2"
            >
              <div class="flex flex-wrap gap-2">
                <div
                  v-for="(hashtag, index) in getHashtagsArray(value)"
                  :key="index"
                  class="badge badge-info gap-2"
                >
                  {{ hashtag }}
                  <button
                    type="button"
                    @click="removeHashtag(category, index)"
                    class="btn btn-ghost btn-xs"
                  >
                    <X class="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>
              <input
                type="text"
                v-model="hashtagCategories[category]"
                class="input input-bordered input-primary w-full"
                placeholder="Add hashtags separated by commas"
              />
            </div>
            <button
              type="button"
              @click="addHashtagCategory"
              class="btn btn-info btn-outline gap-2"
            >
              <Plus class="w-4 h-4" />
              Add Category
            </button>
          </div>
        </div>

        <!-- Engagement Goals -->
        <div class="form-control">
          <label class="label" for="engagement_goals">
            <span class="label-text">Engagement Goals</span>
          </label>
          <div class="flex flex-wrap gap-2 mb-2">
            <div
              v-for="(goal, index) in profile.engagement_goals"
              :key="index"
              class="badge badge-warning gap-2"
            >
              {{ goal }}
              <button
                type="button"
                @click="removeEngagementGoal(index)"
                class="btn btn-ghost btn-xs"
              >
                <X class="h-3.5 w-3.5" />
              </button>
            </div>
          </div>
          <div class="join">
            <input
              id="engagement_goals"
              type="text"
              v-model="newEngagementGoal"
              @keyup.enter="addEngagementGoal"
              placeholder="Add engagement goal and press Enter"
              class="input input-bordered input-primary join-item w-full"
            />
            <button
              type="button"
              @click="addEngagementGoal"
              class="btn btn-warning join-item"
            >
              <Plus class="w-5 h-5" />
            </button>
          </div>
        </div>

        <!-- Location -->
        <div class="form-control">
          <label class="label" for="location">
            <span class="label-text">Location</span>
          </label>
          <input
            id="location"
            type="text"
            v-model="profile.location"
            class="input input-bordered input-primary w-full"
          />
        </div>
      </form>
    </div>
  </div>
</template>
