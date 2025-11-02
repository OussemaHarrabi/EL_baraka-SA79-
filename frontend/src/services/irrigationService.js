import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Irrigation Service - Pump control and AI recommendations
 */
export const irrigationService = {
  // Get AI recommendation
  getRecommendation: async (crop = 'tomatoes') => {
    const response = await axios.get(`${API_BASE_URL}/api/irrigation/recommend`, {
      params: { crop }
    });
    return response.data;
  },
  
  // Get weekly predictions (Mission 4!)
  getPredictWeek: async () => {
    const response = await axios.get(`${API_BASE_URL}/api/irrigation/predict-week`);
    return response.data;
  },
  
  // Start irrigation
  start: async (data) => {
    const response = await axios.post(`${API_BASE_URL}/api/irrigation/start`, data);
    return response.data;
  },
  
  // Stop irrigation
  stop: async (eventId) => {
    const response = await axios.post(`${API_BASE_URL}/api/irrigation/stop/${eventId}`);
    return response.data;
  },
  
  // Get active irrigation
  getActive: async () => {
    const response = await axios.get(`${API_BASE_URL}/api/irrigation/active`);
    return response.data;
  },
  
  // Get history
  getHistory: async (limit = 10) => {
    const response = await axios.get(`${API_BASE_URL}/api/irrigation/history`, {
      params: { limit }
    });
    return response.data;
  },
  
  // Get status of specific event
  getStatus: async (eventId) => {
    const response = await axios.get(`${API_BASE_URL}/api/irrigation/status/${eventId}`);
    return response.data;
  },
};

export default irrigationService;
