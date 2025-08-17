// extractFollowersList.js
if (typeof window.TwitterFollowersExtractor === 'undefined') {
  window.TwitterFollowersExtractor = {
    followersData: [],
    savedCount: 0,
    isScraping: false,
    controlPanel: null,

    // Extract follower details from DOM element
    extractFollowerDetails: function(followerElement) {
      try {
        // Get profile link - more reliable using role attribute
        const profileLinkElement = followerElement.querySelector('a[role="link"]');
        const profileLink = profileLinkElement ? profileLinkElement.getAttribute('href') : null;

        // Get name - multiple strategies for reliability
        let name = null;
        // Strategy 1: Try data-testid first (most reliable)
        const nameByTestId = followerElement.querySelector('[data-testid="UserName"]');
        if (nameByTestId) {
          name = nameByTestId.textContent.trim();
          // Remove @ handle if present in the name
          name = name.split('@')[0].trim();
        }
        // Strategy 2: Look for specific structure patterns
        if (!name) {
          // Look for any div with dir="ltr" that contains spans
          const nameCandidates = followerElement.querySelectorAll('div[dir="ltr"] > span > span');
          if (nameCandidates.length > 0) {
            // First span is usually the name
            name = nameCandidates[0].textContent.trim();
          }
        }
        // Strategy 3: Fallback to any prominent text
        if (!name) {
          const allSpans = followerElement.querySelectorAll('span');
          // Find the first non-empty span that doesn't start with @
          for (const span of allSpans) {
            const text = span.textContent.trim();
            if (text && !text.startsWith('@')) {
              name = text;
              break;
            }
          }
        }

        // Get username - multiple strategies for reliability
        let username = null;
        // Strategy 1: Try data-testid first
        const usernameByTestId = followerElement.querySelector('[data-testid="UserScreenName"]');
        if (usernameByTestId) {
          username = usernameByTestId.textContent.trim();
        }
        // Strategy 2: Look for @ symbol in text
        if (!username) {
          const allSpans = followerElement.querySelectorAll('span');
          // Find span that starts with @
          for (const span of allSpans) {
            const text = span.textContent.trim();
            if (text && text.startsWith('@')) {
              username = text;
              break;
            }
          }
        }
        // Strategy 3: Try to find username in specific position
        if (!username) {
          // Username is often in the second position in follower cards
          const textElements = Array.from(followerElement.querySelectorAll('div[dir="ltr"] span'))
            .map(el => el.textContent.trim())
            .filter(text => text.length > 0);

          if (textElements.length >= 2) {
            // Second text element is often the username
            username = textElements[1];
          }
        }

        // Get bio - combine all text from elements that might contain bio
        let bio = "";
        // Strategy 1: Look for description by data-testid
        const bioByTestId = followerElement.querySelector('[data-testid="UserDescription"]');
        if (bioByTestId) {
          bio = bioByTestId.textContent.trim();
        } else {
          // Strategy 2: Look for text in specific positions or with certain attributes
          const bioCandidates = followerElement.querySelectorAll('div[dir="auto"] span');
          bioCandidates.forEach(el => {
            // Skip if it's likely a name or username element
            const text = el.textContent.trim();
            if (text && text !== name && text !== username) {
              bio += text + " ";
            }
          });
          bio = bio.trim();
        }

        // Get profile image - try multiple selectors
        let profileImageUrl = null;
        // Strategy 1: Look for any img tag
        const allImages = followerElement.querySelectorAll('img');
        if (allImages.length > 0) {
          // First image is usually the profile picture
          profileImageUrl = allImages[0].src;
        }
        // Strategy 2: Try specific attributes that might indicate profile image
        if (!profileImageUrl) {
          const profileImg = followerElement.querySelector('img[alt*="profile"], img[alt*="avatar"]');
          if (profileImg) {
            profileImageUrl = profileImg.src;
          }
        }

        return {
          id: Date.now().toString(),
          name: name,
          username: username?.replace('@', ''),
          bio: bio,
          profileImage: profileImageUrl,
          profileLink: profileLink
        };
      } catch (error) {
        // console.error('Error extracting follower details:', error);
        return null;
      }
    },

    // Scrape followers from the page
    scrapeFollowers: function() {
      if (!this.isScraping) return;

      // Primary strategy: Use data-testid attribute (most reliable)
      let followerElements = document.querySelectorAll('div[data-testid="cellInnerDiv"]');

      // Fallback strategy 1: Look for elements that might contain follower cards
      if (followerElements.length === 0) {
        followerElements = document.querySelectorAll('div[role="row"], div[role="listitem"]');
      }

      // Fallback strategy 2: Look for common container patterns
      if (followerElements.length === 0) {
        // Find the main timeline/list container
        const mainContainer = document.querySelector('[data-testid="primaryColumn"], [role="main"], main');
        if (mainContainer) {
          // Look for direct children that might be follower cards
          followerElements = mainContainer.querySelectorAll(':scope > div > div');
        }
      }

      followerElements.forEach((followerElement) => {
        const followerDetails = this.extractFollowerDetails(followerElement);
        // Only add valid follower details with a username
        if (followerDetails && followerDetails.username &&
            !this.followersData.some(follower => follower.username === followerDetails.username)) {
          this.followersData.push(followerDetails);
          this.savedCount++;
          this.updateControlPanelCount(this.savedCount);
        }
      });

      if (this.isScraping) {
        setTimeout(() => this.scrapeFollowers(), 1000);
      }
    },

    // Update control panel count
    updateControlPanelCount: function(count) {
      if (this.controlPanel) {
        const countElement = this.controlPanel.querySelector('#followerCount');
        if (countElement) {
          countElement.textContent = `Followers: ${count}`;
        }
      }
    },

    // Create control panel
    createControlPanel: function() {
      if (this.controlPanel) return;

      this.controlPanel = document.createElement('div');
      this.controlPanel.style.position = 'fixed';
      this.controlPanel.style.top = '10px';
      this.controlPanel.style.left = '10px';
      this.controlPanel.style.backgroundColor = 'rgba(29, 155, 240, 0.9)';
      this.controlPanel.style.padding = '10px';
      this.controlPanel.style.borderRadius = '8px';
      this.controlPanel.style.zIndex = '1000';
      this.controlPanel.style.color = 'white';

      this.controlPanel.innerHTML = `
        <div id="followerCount" style="margin-bottom: 8px;">Followers: ${this.savedCount}</div>
        <button id="startBtn" style="margin-right: 8px; padding: 4px 8px; border-radius: 4px; background: white; color: rgb(29, 155, 240);">Start</button>
        <button id="stopBtn" style="padding: 4px 8px; border-radius: 4px; background: white; color: rgb(29, 155, 240);">Stop</button>
      `;

      document.body.appendChild(this.controlPanel);

      document.getElementById('startBtn').addEventListener('click', () => {
        this.isScraping = true;
        this.reset();
        this.scrapeFollowers();
      });

      document.getElementById('stopBtn').addEventListener('click', () => {
        this.isScraping = false;
      });
    },

    // Save followers data to backend
    saveFollowers: async function() {
      try {
        if (!this.followersData || !this.followersData.length) {
          throw new Error('No followers data to save');
        }

        const currentUrl = window.location.href;
        const username = currentUrl.split('/followers')[0].split('/').pop();

        if (!username) {
          throw new Error('Could not determine profile username');
        }

        const metadata = {
          url: currentUrl,
          username: username,
          timestamp: new Date().toISOString(),
          type: 'followers',
          source: 'twitter',
          count: this.followersData.length
        };

        const response = await chrome.runtime.sendMessage({
          action: 'saveFollowers',
          content: JSON.stringify(this.followersData, null, 2),
          metadata: metadata
        });

        if (!response || !response.success) {
          throw new Error(response?.error || 'Failed to save followers');
        }

        // console.log('Followers data saved successfully:', response);
        return response;
      } catch (error) {
        // console.error('Error saving followers:', error);
        return { success: false, error: error.message };
      }
    },

    // Check if current URL is a followers page
    isFollowersPage: function() {
      const pathname = location.pathname;
      const userFollowersRegex = /^\/(\w+)\/(following|followers|followers_you_follow|verified_followers)/;
      const listFollowersRegex = /^\/i\/lists\/(\w+)\/followers/;
      return userFollowersRegex.test(pathname) || listFollowersRegex.test(pathname);
    },

    // Reset the extractor
    reset: function() {
      this.followersData = [];
      this.savedCount = 0;
    },

    // Get all extracted followers
    getFollowers: function() {
      return this.followersData;
    }
  };

  // Message listener for communication with Vue components
  chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'extractFollowers') {
      // Start the extraction process
      window.TwitterFollowersExtractor.isScraping = true;
      window.TwitterFollowersExtractor.reset();
      window.TwitterFollowersExtractor.createControlPanel();
      window.TwitterFollowersExtractor.scrapeFollowers();
      sendResponse({ success: true });
      return true;
    } else if (request.action === 'validateFollowersPage') {
      // Check if current page is a followers page
      const isValid = window.TwitterFollowersExtractor.isFollowersPage();
      sendResponse({ success: true, isValid });
      return true;
    } else if (request.action === 'getFollowersCount') {
      // Return the current count of extracted followers
      sendResponse({
        success: true,
        count: window.TwitterFollowersExtractor.savedCount,
        isExtracting: window.TwitterFollowersExtractor.isScraping
      });
      return true;
    } else if (request.action === 'getFollowersData') {
      // Return all extracted follower profiles
      sendResponse({
        success: true,
        profiles: window.TwitterFollowersExtractor.getFollowers()
      });
      return true;
    } else if (request.action === 'stopExtraction') {
      // Stop the extraction process
      window.TwitterFollowersExtractor.isScraping = false;
      if (window.TwitterFollowersExtractor.controlPanel) {
        document.body.removeChild(window.TwitterFollowersExtractor.controlPanel);
        window.TwitterFollowersExtractor.controlPanel = null;
      }

      // Automatically save followers data when extraction stops
      if (window.TwitterFollowersExtractor.followersData.length > 0) {
        window.TwitterFollowersExtractor.saveFollowers()
          .then(result => {
            // console.log('Auto-saving followers on stop:', result);
            sendResponse({ success: true, autoSaved: true, saveResult: result });
          })
          .catch(error => {
            // console.error('Auto-save error:', error);
            sendResponse({ success: true, autoSaved: false, error: error.message });
          });
        return true;
      }

      sendResponse({ success: true, autoSaved: false });
      return true;
    } else if (request.action === 'saveFollowers') {
      // Save followers data
      window.TwitterFollowersExtractor.saveFollowers()
        .then(result => sendResponse(result))
        .catch(error => sendResponse({ success: false, error: error.message }));
      return true;
    }
  });
}
