// frontend\public\background.js
// Import the API service
importScripts('api.js');

// Constant for frame ID
const FRAME_ID = 'tweetxpert-frame';

// Handle extension icon click
chrome.action.onClicked.addListener((tab) => {
  // Skip chrome:// pages for security
  if (!tab.url.startsWith('chrome://')) {
    chrome.scripting
      .executeScript({
        target: { tabId: tab.id },
        // Use function parameter to avoid duplicate FRAME_ID definition
        func: (frameID) => {
          // Function to remove the extension frame and its event listeners
          function removeFrame() {
            const frame = document.getElementById(frameID);
            if (frame) {
              frame.remove();
              document.removeEventListener(
                'click',
                window._extensionClickHandler
              );
              document.removeEventListener(
                'keydown',
                window._extensionKeyHandler
              );
              document.removeEventListener(
                'visibilitychange',
                window._extensionVisibilityHandler
              );
            }
          }

          // Check if frame already exists, if so, remove it
          const existingFrame = document.getElementById(frameID);
          if (existingFrame) {
            removeFrame();
            return;
          }

          // Create iframe for extension UI
          const iframe = document.createElement('iframe');
          iframe.id = frameID;

          // Apply the CSS properties based on App.vue dimensions (380px × 480px)
          iframe.style.cssText = `
          /* ====== Positioning ====== */
          position: fixed;
          right: 20px;
          top: 20px;
          z-index: 2147483647;

          /* ====== Sizing ====== */
          height: 500px;
          width: 380px;

          /* ====== Appearance ====== */
          border: none;
          border-radius: 16px;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
          background: transparent;
          margin: 0;
          padding: 4;
          overflow: hidden;

          /* ====== Visibility ====== */
          display: block;
          visibility: visible;
          opacity: 1;

          /* ====== Color Scheme ====== */
          color-scheme: light;
          `;
          // Set the source URL for the iframe
          iframe.src = chrome.runtime.getURL('index.html');

          // Add a load event listener to ensure the iframe is fully loaded
          iframe.onload = () => {
            // console.log('Iframe loaded successfully');
          };

          // Set additional attributes for better accessibility and performance
          iframe.setAttribute('title', 'TweetXpert Extension');
          iframe.setAttribute('frameborder', '0');
          iframe.setAttribute('allowtransparency', 'true');
          iframe.setAttribute('allow', 'clipboard-read; clipboard-write');

          // Add iframe to the page
          document.body.appendChild(iframe);

          // Setup click event listener to remove frame when clicking outside the iframe
          window._extensionClickHandler = (e) => {
            const frame = document.getElementById(frameID);
            if (frame && !frame.contains(e.target)) {
              removeFrame();
            }
          };

          // Setup keydown event listener to remove frame when Escape is pressed
          window._extensionKeyHandler = (e) => {
            if (e.key === 'Escape') {
              removeFrame();
            }
          };

          // Setup visibility change listener to remove frame when tab is switched
          window._extensionVisibilityHandler = () => {
            if (document.visibilityState === 'hidden') {
              removeFrame();
            }
          };

          // Add event listeners with a slight delay to avoid immediate removal
          setTimeout(() => {
            document.addEventListener('click', window._extensionClickHandler);
            document.addEventListener('keydown', window._extensionKeyHandler);
            document.addEventListener('visibilitychange', window._extensionVisibilityHandler);
          }, 100);
        },
        args: [FRAME_ID]
      })
      .then(() => {
        // console.log('Iframe script injected successfully');
      })
      .catch((err) => {
        // console.error('Failed to inject iframe script:', err);
      });
  } else {
    // console.warn('Cannot inject into chrome:// pages');
  }
});

// Handle messages from popup and content scripts
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'saveFollowers') {
    handleSaveFollowers(request.content, request.metadata)
      .then(result => {
        if (!result.success) {
          // console.error('Followers save failed:', result.error);
        }
        sendResponse(result);
      })
      .catch(error => {
        // console.error('Unexpected error during followers save:', error);
        sendResponse({ success: false, error: error.message || 'An unexpected error occurred' });
      });
    return true;
  } else if (request.action === 'saveContent') {
    handleSaveContent(request.content, request.metadata)
      .then(result => {
        if (!result.success) {
          // console.error('Content save failed:', result.error);
        }
        sendResponse(result);
      })
      .catch(error => {
        // console.error('Unexpected error during content save:', error);
        sendResponse({ success: false, error: error.message || 'An unexpected error occurred' });
      });
    return true;
  } else if (request.action === 'extractProfile') {
    // Forward the extraction request to the content script
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (!tabs || !tabs[0] || !tabs[0].id) {
        sendResponse({ success: false, error: 'No active tab found' });
        return;
      }

      chrome.tabs.sendMessage(tabs[0].id, { action: 'extractProfile' }, (response) => {
        if (chrome.runtime.lastError) {
          sendResponse({ success: false, error: chrome.runtime.lastError.message });
        } else {
          sendResponse(response);
        }
      });
    });
    return true;
  } else if (request.action === 'validateProfile') {
    // Forward the validation request to the content script
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (!tabs || !tabs[0] || !tabs[0].id) {
        sendResponse({ success: false, isValid: false });
        return;
      }

      chrome.tabs.sendMessage(tabs[0].id, { action: 'validateProfile' }, (response) => {
        if (chrome.runtime.lastError) {
          sendResponse({ success: false, isValid: false });
        } else {
          sendResponse(response);
        }
      });
    });
    return true;
  } else if (request.action === 'validateFollowersPage') {
    // Handle followers page validation
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (!tabs || !tabs[0] || !tabs[0].id) {
        sendResponse({ success: false, isValid: false });
        return;
      }

      // Check if URL is a valid Twitter/X followers page
      const url = tabs[0].url;
      const isValid = url && (
        url.includes('twitter.com') || url.includes('x.com')
      ) && url.includes('/followers');

      sendResponse({ success: true, isValid: isValid });
    });
    return true;
  } else if (request.action === 'extractFollowers') {
    // Forward the extraction request to the content script
    chrome.tabs.query({ active: true, currentWindow: true }, async (tabs) => {
      if (!tabs || !tabs[0] || !tabs[0].id) {
        sendResponse({ success: false, error: 'No active tab found' });
        return;
      }

      try {
        // First ensure the extractFollowersList.js script is loaded
        await chrome.scripting.executeScript({
          target: { tabId: tabs[0].id },
          files: ['extractFollowersList.js']
        });

        // Then send the message to extract followers
        chrome.tabs.sendMessage(tabs[0].id, { action: 'extractFollowers' }, (response) => {
          if (chrome.runtime.lastError) {
            sendResponse({ success: false, error: chrome.runtime.lastError.message });
          } else {
            sendResponse(response || { success: false, error: 'No response from content script' });
          }
        });
      } catch (error) {
        // console.warn('Script injection warning:', error);
        sendResponse({ success: false, error: 'Failed to inject followers script' });
      }
    });
    return true;
  } else if (request.action === 'ensureContentScriptLoaded') {
    chrome.tabs.query({ active: true, currentWindow: true }, async (tabs) => {
      if (!tabs || !tabs.length) {
        sendResponse({ success: false, error: 'No active tab found' });
        return;
      }

      try {
        await chrome.scripting.executeScript({
          target: { tabId: tabs[0].id },
          files: ['analyzeProfile.js']
        });
        sendResponse({ success: true });
      } catch (error) {
        // console.warn('Script injection warning (might already be injected):', error);
        // We still return success because the error might just be that the script is already there
        sendResponse({ success: true });
      }
    });
    return true;
  } else if (request.action === 'ensureFollowersScriptLoaded') {
    chrome.tabs.query({ active: true, currentWindow: true }, async (tabs) => {
      if (!tabs || !tabs.length) {
        sendResponse({ success: false, error: 'No active tab found' });
        return;
      }

      try {
        await chrome.scripting.executeScript({
          target: { tabId: tabs[0].id },
          files: ['extractFollowersList.js']
        });
        sendResponse({ success: true });
      } catch (error) {
        // console.warn('Followers script injection warning (might already be injected):', error);
        // We still return success because the error might just be that the script is already there
        sendResponse({ success: true });
      }
    });
    return true;
  }
});

// Save content to file via backend server
async function handleSaveContent(content, metadata) {
  try {
    // Validate content and metadata
    if (content === undefined || content === null) {
      throw new Error('Content is required');
    }

    // Convert content to string if it's not already
    const contentStr = String(content).trim();
    if (!contentStr) {
      throw new Error('Invalid content format');
    }

    if (!metadata || !metadata.url || !metadata.timestamp || !metadata.type) {
      throw new Error('Missing required metadata');
    }

    // Ensure content is properly formatted and has minimum length
    if (contentStr.length < 10) {
      throw new Error('Content is too short to be saved');
    }

    // Use the centralized API service
    const result = await api.saveContent(contentStr, {
      ...metadata,
      contentLength: contentStr.length
    });

    return { success: true, data: result };
  } catch (error) {
    // console.error('Save content error:', error);
    return {
      success: false,
      error: error.message || 'Failed to save content'
    };
  }
}

// Save followers data to backend server
async function handleSaveFollowers(content, metadata) {
  try {
    // Validate content and metadata
    if (content === undefined || content === null) {
      throw new Error('Follower content is required');
    }

    // Convert content to string if it's not already
    const contentStr = String(content).trim();
    if (!contentStr) {
      throw new Error('Invalid follower content format');
    }

    if (!metadata || !metadata.url || !metadata.timestamp || !metadata.type || !metadata.username) {
      throw new Error('Missing required metadata for followers');
    }

    // Ensure content is properly formatted and has minimum length
    if (contentStr.length < 10) {
      throw new Error('Follower content is too short to be saved');
    }

    // Extract username from Twitter/X URL or use the one provided
    const urlUsername = metadata.username || '';
    if (!urlUsername) {
      throw new Error('Could not determine profile username');
    }

    // Use the centralized API service
    const result = await api.saveFollowers(contentStr, {
      ...metadata,
      username: urlUsername,
      contentLength: contentStr.length
    });

    return { success: true, data: result };
  } catch (error) {
    // console.error('Save followers error:', error);
    return {
      success: false,
      error: error.message || 'Failed to save followers'
    };
  }
}