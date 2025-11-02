import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Story Service - All Tunisian story endpoints
 */
export const storyService = {
  // Get soil status story
  getSoilStatus: async () => {
    const response = await axios.get(`${API_BASE_URL}/api/story/soil-status`);
    return response.data;
  },
  
  // Get irrigation needed story
  getIrrigationNeeded: async (crop = 'tomatoes') => {
    const response = await axios.get(`${API_BASE_URL}/api/story/irrigation-needed`, {
      params: { crop }
    });
    return response.data;
  },
  
  // Get weather story
  getWeather: async () => {
    const response = await axios.get(`${API_BASE_URL}/api/story/weather`);
    return response.data;
  },
  
  // Get pump status story
  getPumpStatus: async () => {
    const response = await axios.get(`${API_BASE_URL}/api/story/pump-status`);
    return response.data;
  },
  
  // Get savings story
  getSavings: async (period = 'week') => {
    const response = await axios.get(`${API_BASE_URL}/api/story/savings`, {
      params: { period }
    });
    return response.data;
  },
  
  // Get weekly summary
  getLastWeek: async () => {
    const response = await axios.get(`${API_BASE_URL}/api/story/last-week`);
    return response.data;
  },
  
  // Get crop progress
  getCropProgress: async (crop = 'tomatoes') => {
    const response = await axios.get(`${API_BASE_URL}/api/story/crop-progress`, {
      params: { crop }
    });
    return response.data;
  },
  
  // Get alerts
  getAlerts: async () => {
    const response = await axios.get(`${API_BASE_URL}/api/story/alerts`);
    return response.data;
  },
};

export default storyService;
