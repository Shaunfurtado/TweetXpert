// frontend\public\analyzeProfile.js
// Check if the namespace exists to prevent redeclaration
if (typeof window.ProfileAnalyzer === 'undefined') {
  window.ProfileAnalyzer = {
    isObserving: false,
    observer: null,
    lastExtractedData: null,
    lastExtractedTime: 0,
    debounceTimeout: null,
    temporaryTweets: new Map(), // Store tweets by their IDs

    // Profile data extraction function
    extractProfileData: function() {
      try {
        const getText = (selector) => {
          const element = document.querySelector(selector);
          return element ? element.textContent.trim() : null;
        };

        const getFollowerCount = (selector) => {
          const element = document.querySelector(selector);
          if (!element) return null;

          const text = element.textContent.trim();
          const match = text.match(/^([\d,.]+)([KkMm]?)/); // Modified regex
          if (!match) return text;

          let number = match[1].replace(/,/g, ''); // Remove commas
          const suffix = match[2].toUpperCase();

          if (suffix === 'K') {
            number = parseFloat(number) * 1000;
          } else if (suffix === 'M') {
            number = parseFloat(number) * 1000000;
          }

          return number.toString(); // Return as a string to maintain consistency
        };

        // Extract tweets from the timeline
        const extractTweets = () => {
          // Ensure temporaryTweets exists and has values
          if (!this.temporaryTweets) {
            this.temporaryTweets = new Map();
            return [];
          }
          // Return all accumulated tweets from the temporary storage
          return Array.from(this.temporaryTweets.values());
        };

        // Extract profile header image and avatar
        const getImageUrl = (selector) => {
          const img = document.querySelector(selector);
          return img ? img.src : null;
        };

        // Get the URL of the current page
        const getCurrentUrl = () => window.location.href;

        // Get the username from the URL
        const getUsernameFromUrl = () => {
          const pathParts = window.location.pathname.split('/').filter(part => part);
          return pathParts.length > 0 ? pathParts[0] : null;
        };

        // Extract profile data
        const profile = {
          name: getText('[data-testid="UserName"]')?.replace(/^@/, '').split('@')[0] || null,
          handle: getText('[data-testid="UserScreenName"]') || getUsernameFromUrl(),
          bio: getText('[data-testid="UserDescription"]'),
          location: getText('[data-testid="UserLocation"]'),
          website: getText('[data-testid="UserUrl"]'),
          joinDate: getText('[data-testid="UserJoinDate"]'),
          profileUrl: getCurrentUrl(),
          headerImageUrl: getImageUrl('[data-testid="UserProfileHeader_img"]'),
          avatarUrl: getImageUrl('[data-testid="UserAvatar-Container"] img'),
          stats: {
            followers: getFollowerCount('[href$="/verified_followers"]'),
            following: getFollowerCount('[href$="/following"]'),
            tweets: getText('[data-testid="titleContainer"] span')
          },
          tweets: extractTweets()
        };

        // Validate essential profile data
        if (!profile.handle && !profile.name) {
          throw new Error('Could not extract basic profile information');
        }

        return {
          success: true,
          data: profile
        };
      } catch (error) {
        // console.error('Profile extraction error:', error);
        return {
          success: false,
          error: error.message || 'Failed to extract profile data'
        };
      }
    },

    // Debounce function to avoid multiple rapid extractions
    debounceExtraction: function(callback, delay = 1000) {
      clearTimeout(this.debounceTimeout);
      this.debounceTimeout = setTimeout(callback, delay);
    },

    // Save the extracted profile data
    saveProfileData: async function(data, isManualExtraction = false) {
      try {
        // Avoid saving duplicate data in short time periods
        const now = Date.now();
        if (
          this.lastExtractedData &&
          this.lastExtractedTime > now - 10000 &&
          JSON.stringify(this.lastExtractedData) === JSON.stringify(data)
        ) {
          // console.log('Skipping duplicate profile data save');
          return;
        }

        this.lastExtractedData = data;
        this.lastExtractedTime = now;

        // Only send to backend if it's a manual extraction
        if (isManualExtraction) {
          // Send message to background script to save the data
          const response = await chrome.runtime.sendMessage({
            action: 'saveContent',
            content: JSON.stringify(data, null, 2),
            metadata: {
              url: window.location.href,
              timestamp: new Date().toISOString(),
              type: 'profile',
              source: 'twitter',
              username: data.handle
            }
          });

          if (!response || !response.success) {
            throw new Error(response?.error || 'Failed to save profile data');
          }

          // console.log('Profile data saved successfully:', response);
          return response;
        }
      } catch (error) {
        // console.error('Save profile data error:', error);
        return {
          success: false,
          error: error.message
        };
      }
    },

    // Start observing DOM changes
    startObserver: function() {
      if (this.isObserving) return;

      // Create a new MutationObserver instance
      this.observer = new MutationObserver((mutations) => {
        // Only proceed if we're on a profile page
        if (!this.isProfilePage()) return;

        // Check for new tweets
        mutations.forEach(mutation => {
          const tweetElements = mutation.target.querySelectorAll('[data-testid="tweet"]');
          if (tweetElements.length > 0) {
            tweetElements.forEach(tweetEl => {
              const tweetId = tweetEl.getAttribute('data-tweet-id') ||
                            tweetEl.querySelector('a[href*="/status/"]')?.href.split('/status/')[1];

              // Only process new tweets
              if (tweetId && !this.temporaryTweets.has(tweetId)) {
                const tweetData = {
                  text: tweetEl.querySelector('[data-testid="tweetText"]')?.textContent.trim() || '',
                  timestamp: tweetEl.querySelector('time')?.getAttribute('datetime') || null,
                  likes: tweetEl.querySelector('[data-testid="like"]')?.closest('[role="button"]')?.textContent.trim() || '0',
                  id: tweetId
                };
                this.temporaryTweets.set(tweetId, tweetData);
              }
            });
          }
        });

        // Check if relevant profile elements have changed
        const hasProfileChanges = mutations.some(mutation => {
          // Check if the mutation target or its parent nodes contain profile elements
          return mutation.target.querySelector('[data-testid="UserName"]') ||
                 mutation.target.closest('[data-testid="UserName"]') ||
                 mutation.target.querySelector('[data-testid="UserProfileHeader"]') ||
                 mutation.target.closest('[data-testid="UserProfileHeader"]') ||
                 mutation.target.querySelector('[data-testid="primaryColumn"]') ||
                 mutation.target.closest('[data-testid="primaryColumn"]');
        });

        if (hasProfileChanges) {
          this.debounceExtraction(() => {
            // console.log('Profile changes detected, extracting data...');
            const extracted = this.extractProfileData();
            if (extracted.success && extracted.data) {
              this.saveProfileData(extracted.data);
            }
          }, 1500); // Wait for DOM to stabilize
        }
      });

      // Start observing the entire document with all types of mutations
      this.observer.observe(document.body, {
        childList: true,
        subtree: true,
        attributes: true,
        characterData: true
      });

      this.isObserving = true;
      // console.log('Profile observer started');

      // Initial extraction attempt
      setTimeout(() => {
        if (this.isProfilePage()) {
          // console.log('Initial profile extraction...');
          const extracted = this.extractProfileData();
          if (extracted.success && extracted.data) {
            this.saveProfileData(extracted.data);
          }
        }
      }, 2000);
    },

    // Stop the observer
    stopObserver: function() {
      if (this.observer) {
        this.observer.disconnect();
        this.observer = null;
        this.isObserving = false;
        // console.log('Profile observer stopped');
      }
    },

    // Check if current page is a profile page
    isProfilePage: function() {
      try {
        const url = new URL(window.location.href);
        const hostname = url.hostname;
        const pathname = url.pathname;

        // Check if we're on Twitter/X
        if (!(hostname === 'x.com' || hostname === 'twitter.com' || hostname.endsWith('twitter.com'))) {
          return false;
        }

        // Extract the path segments
        const pathParts = pathname.split('/').filter(part => part);

        // Check if we're on a profile page (username only in path, not a system page)
        if (pathParts.length === 1) {
          const username = pathParts[0];
          return username && !['home', 'explore', 'notifications', 'messages', 'settings'].includes(username);
        }

        return false;
      } catch (error) {
        // console.error('Error checking if profile page:', error);
        return false;
      }
    },

    // Store profiles in localStorage to prevent mixing data between profiles
    storeProfileLocally: function(username, data) {
      try {
        if (!username) return;

        // Get existing profiles or initialize empty object
        const storedProfiles = JSON.parse(localStorage.getItem('tweetxpert_profiles') || '{}');

        // Update the profile data for this username
        storedProfiles[username] = {
          data: data,
          timestamp: new Date().toISOString()
        };

        // Save back to localStorage
        localStorage.setItem('tweetxpert_profiles', JSON.stringify(storedProfiles));
        // console.log(`Profile data for ${username} stored locally`);
      } catch (error) {
        // console.error('Error storing profile locally:', error);
      }
    },

    // Get profile from localStorage
    getStoredProfile: function(username) {
      try {
        if (!username) return null;

        const storedProfiles = JSON.parse(localStorage.getItem('tweetxpert_profiles') || '{}');
        return storedProfiles[username] || null;
      } catch (error) {
        // console.error('Error getting stored profile:', error);
        return null;
      }
    },

    // Manual extraction function to be called when the Analyze button is clicked
    manualExtractAndSave: function() {
      if (!this.isProfilePage()) {
        return { success: false, error: 'Not on a profile page' };
      }

      const extracted = this.extractProfileData();
      if (extracted.success && extracted.data) {
        // Store locally first
        this.storeProfileLocally(extracted.data.handle, extracted.data);

        // Then save to backend with manual flag
        this.saveProfileData(extracted.data, true);
      }
      return extracted;
    },

    // Initialize the profile analyzer
    init: function() {
      // Set up URL tracking and profile monitoring
      let lastUrl = window.location.href;
      let isCurrentlyProfilePage = this.isProfilePage();

      // Start monitoring for profile pages immediately
      if (isCurrentlyProfilePage) {
        this.startObserver();
      }

      // Check for URL changes and profile status periodically
      setInterval(() => {
        const currentUrl = window.location.href;
        const currentlyProfilePage = this.isProfilePage();

        // Handle URL changes
        if (currentUrl !== lastUrl) {
          lastUrl = currentUrl;
          this.temporaryTweets.clear(); // Clear tweets when URL changes

          // Stop previous observer if exists
          this.stopObserver();

          // If new URL is a profile page, start observing
          if (currentlyProfilePage) {
            this.startObserver();
          }
        }
        // Handle case where URL hasn't changed but page became a profile page
        else if (currentlyProfilePage && !isCurrentlyProfilePage) {
          this.startObserver();
        }
        // Handle case where page is no longer a profile page
        else if (!currentlyProfilePage && isCurrentlyProfilePage) {
          this.stopObserver();
          this.temporaryTweets.clear();
        }

        isCurrentlyProfilePage = currentlyProfilePage;
      }, 1000);
    }
  };

  // Message listener
  chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'extractProfile') {
      // On-demand profile extraction - only when the Analyze button is clicked
      const result = window.ProfileAnalyzer.manualExtractAndSave();
      sendResponse(result);
      return true;
    } else if (request.action === 'validateProfile') {
      // Check if current page is a profile page
      const isValid = window.ProfileAnalyzer.isProfilePage();
      sendResponse({ isValid });
      return true;
    } else if (request.action === 'storeProfileLocally') {
      // Store profile data in localStorage
      window.ProfileAnalyzer.storeProfileLocally(request.username, request.data);
      sendResponse({ success: true });
      return true;
    }
  });

  // Initialize the profile analyzer when the content script is loaded
  window.ProfileAnalyzer.init();
}
