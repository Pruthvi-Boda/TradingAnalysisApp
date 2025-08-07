import axios from 'axios';

// Configure your backend API base URL here
const API_BASE_URL = 'http://localhost:8000'; // Change this to your actual backend URL

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000, // 30 seconds timeout for analysis
  headers: {
    'Content-Type': 'multipart/form-data',
  },
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log('API Request:', {
      method: config.method?.toUpperCase(),
      url: config.url,
      data: config.data ? 'FormData' : null,
    });
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for logging and error handling
api.interceptors.response.use(
  (response) => {
    console.log('API Response:', {
      status: response.status,
      url: response.config.url,
      data: response.data ? 'Data received' : 'No data',
    });
    return response;
  },
  (error) => {
    console.error('API Response Error:', {
      status: error.response?.status,
      message: error.message,
      url: error.config?.url,
    });
    return Promise.reject(error);
  }
);

/**
 * Upload and analyze a chart image
 * @param {Object} imageData - Image data from image picker
 * @returns {Promise} Analysis result
 */
export const analyzeChartImage = async (imageData) => {
  try {
    // Create FormData for file upload
    const formData = new FormData();
    
    formData.append('image', {
      uri: imageData.uri,
      type: imageData.type || 'image/jpeg',
      name: imageData.fileName || 'chart.jpg',
    });

    // Add additional metadata if available
    if (imageData.width) formData.append('width', imageData.width);
    if (imageData.height) formData.append('height', imageData.height);

    const response = await api.post('/api/analyze-chart', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });

    if (response.data && response.data.success) {
      return response.data.result;
    } else {
      throw new Error(response.data?.message || 'Analysis failed');
    }
  } catch (error) {
    console.error('Chart analysis error:', error);
    
    if (error.response) {
      // Server responded with error status
      const message = error.response.data?.message || `Server error: ${error.response.status}`;
      throw new Error(message);
    } else if (error.request) {
      // Request was made but no response received
      throw new Error('No response from server. Please check your internet connection.');
    } else {
      // Something else happened
      throw new Error(error.message || 'An unexpected error occurred');
    }
  }
};

/**
 * Get analysis history from server (if implementing server-side storage)
 * @returns {Promise} Array of past analyses
 */
export const getAnalysisHistory = async () => {
  try {
    const response = await api.get('/api/analysis-history');
    return response.data.analyses || [];
  } catch (error) {
    console.error('Get history error:', error);
    throw new Error('Failed to fetch analysis history');
  }
};

/**
 * Save analysis to server (if implementing server-side storage)
 * @param {Object} analysisData - Analysis data to save
 * @returns {Promise} Save result
 */
export const saveAnalysis = async (analysisData) => {
  try {
    const response = await api.post('/api/save-analysis', analysisData);
    return response.data;
  } catch (error) {
    console.error('Save analysis error:', error);
    throw new Error('Failed to save analysis');
  }
};

/**
 * Delete analysis from server (if implementing server-side storage)
 * @param {string} analysisId - ID of analysis to delete
 * @returns {Promise} Delete result
 */
export const deleteAnalysis = async (analysisId) => {
  try {
    const response = await api.delete(`/api/analysis/${analysisId}`);
    return response.data;
  } catch (error) {
    console.error('Delete analysis error:', error);
    throw new Error('Failed to delete analysis');
  }
};

/**
 * Get model information and health check
 * @returns {Promise} Model status and info
 */
export const getModelInfo = async () => {
  try {
    const response = await api.get('/api/model-info');
    return response.data;
  } catch (error) {
    console.error('Model info error:', error);
    throw new Error('Failed to get model information');
  }
};

/**
 * Test API connectivity
 * @returns {Promise} Health check result
 */
export const healthCheck = async () => {
  try {
    const response = await api.get('/api/health');
    return response.data;
  } catch (error) {
    console.error('Health check error:', error);
    throw new Error('API is not accessible');
  }
};

// Export configured axios instance for custom requests
export { api };
export default api;
