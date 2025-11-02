import axios from 'axios'

// Get API URL from environment or default to localhost
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Create axios instance
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
apiClient.interceptors.response.use(
  (response) => response.data,
  (error) => {
    // Handle errors globally - support Tunisian error messages
    const message = error.response?.data?.detail || error.response?.data?.message || error.message || 'حدث خطأ، حاول مرة أخرى'
    console.error('API Error:', message)
    return Promise.reject(new Error(message))
  }
)

// Mock API functions
const mockApi = {
  getSensorData: async () => {
    await delay()
    return mockDashboardData
  },

  getSensorHistory: async (period = 'today') => {
    await delay()
    return mockMonitorData
  },

  getPumpStatus: async () => {
    await delay()
    return {
      status: mockDashboardData.pumpStatus,
      lastWatered: mockDashboardData.lastWatered
    }
  },

  controlPump: async (action) => {
    await delay(1000)
    return {
      success: true,
      status: action,
      message: `Pump ${action === 'on' ? 'started' : 'stopped'} successfully`
    }
  },

  getRecommendation: async () => {
    await delay()
    return mockScheduleData.aiRecommendation
  },

  getUpcomingSchedule: async () => {
    await delay()
    return mockScheduleData.upcomingSchedule
  },

  updateSchedule: async (schedule) => {
    await delay()
    return {
      success: true,
      message: 'Schedule updated successfully'
    }
  },

  getSettings: async () => {
    await delay()
    return mockSettingsData
  },

  updateSettings: async (settings) => {
    await delay()
    return {
      success: true,
      message: 'Settings updated successfully',
      data: settings
    }
  },

  getActivityLog: async (filters = {}) => {
    await delay()
    let activities = [...mockActivityLog]
    
    // Filter by type if specified
    if (filters.type && filters.type !== 'all') {
      activities = activities.filter(a => a.type === filters.type)
    }
    
    return activities
  },

  getWeatherForecast: async () => {
    await delay()
    return mockDashboardData.weatherForecast
  }
}

// Real API functions (to be implemented when backend is ready)
const realApi = {
  getSensorData: () => apiClient.get('/sensor/latest'),
  getSensorHistory: (period) => apiClient.get(`/sensor/history?period=${period}`),
  getPumpStatus: () => apiClient.get('/pump/status'),
  controlPump: (action) => apiClient.post('/pump/control', { action }),
  getRecommendation: () => apiClient.get('/schedule/recommendation'),
  getUpcomingSchedule: () => apiClient.get('/schedule/upcoming'),
  updateSchedule: (schedule) => apiClient.post('/schedule/update', schedule),
  getSettings: () => apiClient.get('/settings'),
  updateSettings: (settings) => apiClient.put('/settings', settings),
  getActivityLog: (filters) => apiClient.get('/activity', { params: filters }),
  getWeatherForecast: () => apiClient.get('/weather/forecast')
}

// Export the appropriate API based on USE_MOCK flag
export const api = USE_MOCK ? mockApi : realApi

export default api
