// public/api.js

const API_URL = 'http://localhost:5000/api';

/**
 * Generic function to handle API requests
 * @param {string} endpoint - API endpoint
 * @param {Object} options - Fetch options
 * @returns {Promise<any>} - Parsed response data
 */
async function fetchData(endpoint, options = {}) {
  try {
    const url = `${API_URL}/${endpoint}`;
    const response = await fetch(url, options);
    const data = await response.json();
    return data;
  } catch (error) {
    console.error(`API error (${endpoint}):`, error);
    throw error;
  }
}

// Export API methods directly as global variables for service worker access
self.api = {
  // Tweet generation
  generateTweet: async (profileAnalysisId) => {
    return fetchData('generate', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ profile_analysis_id: profileAnalysisId }),
    });
  },

  // Thread generation
  generateThread: async (profileAnalysisId) => {
    return fetchData('generate_thread', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ profile_analysis_id: profileAnalysisId }),
    });
  },

  // Content history
  getContentHistory: async () => {
    return fetchData('content-history');
  },

  // Tweet operations
  deleteTweet: async (tweetId) => {
    return fetchData(`tweet/${tweetId}`, {
      method: 'DELETE',
    });
  },

  // Thread operations
  deleteThread: async (threadId) => {
    return fetchData(`thread/${threadId}`, {
      method: 'DELETE',
    });
  },

  // Profile analyses
  getProfileAnalyses: async () => {
    return fetchData('profile-analyses');
  },

  deleteProfileAnalysis: async (profileId) => {
    return fetchData(`profile-analysis/${profileId}`, {
      method: 'DELETE',
    });
  },

  // Profile operations
  getProfile: async () => {
    return fetchData('profile');
  },

  updateProfile: async (profileData) => {
    return fetchData('profile', {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(profileData),
    });
  },

  // Profile analysis
  analyzeProfile: async (profileData) => {
    return fetchData('analyze-profile', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ profile_data: profileData }),
    });
  },

  // Integrated workflow
  getIntegratedAnalysisStatus: async () => {
    return fetchData('integrated-analysis/status');
  },

  runIntegratedAnalysis: async (documentText) => {
    return fetchData('integrated-analysis', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ document_text: documentText }),
    });
  },

  getCompatibility: async (username) => {
    return fetchData(`compatibility/${username}`);
  },

  deleteCompatibilityScore: async (username, profileUsername) => {
    return fetchData(`compatibility/${username}/${profileUsername}`, {
      method: 'DELETE',
    });
  },

  getDocumentAnalysis: async (username) => {
    return fetchData(`document-analysis/${username}`);
  },

  // Save content
  saveContent: async (content, metadata) => {
    return fetchData('save', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        content: content,
        metadata: metadata
      }),
    });
  },

  // Save followers data
  saveFollowers: async (content, metadata) => {
    return fetchData('save-followers', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        content: content,
        metadata: metadata
      }),
    });
  },
};