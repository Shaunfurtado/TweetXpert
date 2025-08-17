import { defineStore } from 'pinia'

export const useContentStore = defineStore('content', {
  state: () => ({
    tweet: {
      content: '',
      generationId: null,
    },
    thread: {
      content: [],
      generationId: null,
      threadId: null,
    },
    profile: {
      avatar_code: null,
    },
  }),

  actions: {
    clearAllContent() {
      this.clearTweet()
      this.clearThread()
      this.clearProfileAvatar()
    },

    setTweet(content, generationId) {
      this.tweet.content = content
      this.tweet.generationId = generationId
      // Persist to localStorage
      localStorage.setItem('tweet', JSON.stringify(this.tweet))
    },

    setThread(content, generationId, threadId) {
      this.thread.content = content
      this.thread.generationId = generationId
      this.thread.threadId = threadId
      // Persist to localStorage
      localStorage.setItem('thread', JSON.stringify(this.thread))
    },

    clearTweet() {
      this.tweet.content = ''
      this.tweet.generationId = null
      localStorage.removeItem('tweet')
    },

    clearThread() {
      this.thread.content = []
      this.thread.generationId = null
      this.thread.threadId = null
      localStorage.removeItem('thread')
    },

    setProfileAvatar(avatarCode) {
      if (avatarCode) {  // Only update if avatarCode exists
        this.profile.avatar_code = avatarCode
        localStorage.setItem('profile_avatar', avatarCode)
      }
    },

    clearProfileAvatar() {  // Add method to clear avatar
      this.profile.avatar_code = null
      localStorage.removeItem('profile_avatar')
    },

    // Initialize store from localStorage
    async initializeStore() {
      try {
        // Load profile avatar first
        const savedAvatar = localStorage.getItem('profile_avatar')
        if (savedAvatar) {
          this.profile.avatar_code = savedAvatar
        }

        // Load saved content
        const savedTweet = localStorage.getItem('tweet')
        if (savedTweet) {
          const parsedTweet = JSON.parse(savedTweet)
          this.tweet = {
            content: parsedTweet.content || '',
            generationId: parsedTweet.generationId || null
          }
        }

        const savedThread = localStorage.getItem('thread')
        if (savedThread) {
          const parsedThread = JSON.parse(savedThread)
          this.thread = {
            content: Array.isArray(parsedThread.content) ? parsedThread.content : [],
            generationId: parsedThread.generationId || null,
            threadId: parsedThread.threadId || null
          }
        }

        // Ensure profile data is loaded immediately
        if (!this.profile.avatar_code) {
          const profileData = localStorage.getItem('profile_data')
          if (profileData) {
            const parsedProfile = JSON.parse(profileData)
            if (parsedProfile.avatar_code) {
              this.profile.avatar_code = parsedProfile.avatar_code
              localStorage.setItem('profile_avatar', parsedProfile.avatar_code)
            }
          }
        }
      } catch (error) {
        console.error('Error initializing store:', error)
        // Reset to default state if there's an error
        this.clearAllContent()
      }
    },
  },
})
