import { create } from 'zustand'
import api from '../services/api'

const useStore = create((set, get) => ({
  // Sensor data state
  sensorData: {
    soilMoisture: null,
    temperature: null,
    humidity: null,
    lastUpdated: null
  },

  // Pump state
  pumpState: {
    status: 'off',
    lastWatered: null,
    isWatering: false
  },

  // Schedule state
  schedule: {
    recommendation: null,
    upcomingEvents: [],
    smartMode: true
  },

  // Settings state
  settings: {
    notifications: {
      sms: true,
      lowMoisture: true,
      pumpProblems: true,
      dailySummary: false,
      phoneNumber: ''
    },
    farmDetails: {
      cropType: 'tomatoes',
      fieldSize: 0,
      fieldName: '',
      location: ''
    },
    thresholds: {
      lowMoisture: 30,
      optimalMin: 50,
      optimalMax: 70
    }
  },

  // UI state
  ui: {
    isLoading: false,
    error: null,
    activeTab: '/',
    toast: null
  },

  // Dashboard data
  dashboardData: null,
  monitorData: null,
  activityLog: [],

  // Actions
  setLoading: (isLoading) => set((state) => ({
    ui: { ...state.ui, isLoading }
  })),

  setError: (error) => set((state) => ({
    ui: { ...state.ui, error }
  })),

  setActiveTab: (activeTab) => set((state) => ({
    ui: { ...state.ui, activeTab }
  })),

  showToast: (toast) => set((state) => ({
    ui: { ...state.ui, toast }
  })),

  hideToast: () => set((state) => ({
    ui: { ...state.ui, toast: null }
  })),

  // Fetch sensor data
  fetchSensorData: async () => {
    try {
      set((state) => ({ ui: { ...state.ui, isLoading: true, error: null } }))
      const data = await api.getSensorData()
      set({
        dashboardData: data,
        sensorData: {
          soilMoisture: data.soilMoisture,
          temperature: data.temperature,
          humidity: data.weatherForecast?.tomorrow?.tempHigh,
          lastUpdated: new Date().toISOString()
        },
        pumpState: {
          status: data.pumpStatus,
          lastWatered: data.lastWatered,
          isWatering: data.pumpStatus === 'on'
        }
      })
      set((state) => ({ ui: { ...state.ui, isLoading: false } }))
    } catch (error) {
      set((state) => ({
        ui: { ...state.ui, isLoading: false, error: error.message }
      }))
    }
  },

  // Fetch monitor data
  fetchMonitorData: async (period = 'today') => {
    try {
      set((state) => ({ ui: { ...state.ui, isLoading: true, error: null } }))
      const data = await api.getSensorHistory(period)
      set({ monitorData: data })
      set((state) => ({ ui: { ...state.ui, isLoading: false } }))
    } catch (error) {
      set((state) => ({
        ui: { ...state.ui, isLoading: false, error: error.message }
      }))
    }
  },

  // Control pump
  controlPump: async (action) => {
    try {
      set((state) => ({
        pumpState: { ...state.pumpState, isWatering: true }
      }))
      const result = await api.controlPump(action)
      set((state) => ({
        pumpState: {
          ...state.pumpState,
          status: action,
          isWatering: false,
          lastWatered: action === 'on' ? new Date().toISOString() : state.pumpState.lastWatered
        },
        ui: {
          ...state.ui,
          toast: {
            type: 'success',
            message: result.message
          }
        }
      }))
      // Refresh sensor data after pump action
      get().fetchSensorData()
    } catch (error) {
      set((state) => ({
        pumpState: { ...state.pumpState, isWatering: false },
        ui: {
          ...state.ui,
          toast: {
            type: 'error',
            message: error.message
          }
        }
      }))
    }
  },

  // Fetch schedule
  fetchSchedule: async () => {
    try {
      set((state) => ({ ui: { ...state.ui, isLoading: true, error: null } }))
      const [recommendation, upcomingEvents] = await Promise.all([
        api.getRecommendation(),
        api.getUpcomingSchedule()
      ])
      set((state) => ({
        schedule: {
          ...state.schedule,
          recommendation,
          upcomingEvents
        }
      }))
      set((state) => ({ ui: { ...state.ui, isLoading: false } }))
    } catch (error) {
      set((state) => ({
        ui: { ...state.ui, isLoading: false, error: error.message }
      }))
    }
  },

  // Toggle smart mode
  toggleSmartMode: async () => {
    const newSmartMode = !get().schedule.smartMode
    set((state) => ({
      schedule: { ...state.schedule, smartMode: newSmartMode }
    }))
    try {
      await api.updateSchedule({ smartMode: newSmartMode })
      set((state) => ({
        ui: {
          ...state.ui,
          toast: {
            type: 'success',
            message: `Smart mode ${newSmartMode ? 'enabled' : 'disabled'}`
          }
        }
      }))
    } catch (error) {
      // Revert on error
      set((state) => ({
        schedule: { ...state.schedule, smartMode: !newSmartMode },
        ui: {
          ...state.ui,
          toast: {
            type: 'error',
            message: error.message
          }
        }
      }))
    }
  },

  // Fetch settings
  fetchSettings: async () => {
    try {
      set((state) => ({ ui: { ...state.ui, isLoading: true, error: null } }))
      const data = await api.getSettings()
      set({ settings: data })
      set((state) => ({ ui: { ...state.ui, isLoading: false } }))
    } catch (error) {
      set((state) => ({
        ui: { ...state.ui, isLoading: false, error: error.message }
      }))
    }
  },

  // Update settings
  updateSettings: async (newSettings) => {
    try {
      const result = await api.updateSettings(newSettings)
      set({ settings: newSettings })
      set((state) => ({
        ui: {
          ...state.ui,
          toast: {
            type: 'success',
            message: result.message
          }
        }
      }))
    } catch (error) {
      set((state) => ({
        ui: {
          ...state.ui,
          toast: {
            type: 'error',
            message: error.message
          }
        }
      }))
    }
  },

  // Fetch activity log
  fetchActivityLog: async (filters = {}) => {
    try {
      set((state) => ({ ui: { ...state.ui, isLoading: true, error: null } }))
      const data = await api.getActivityLog(filters)
      set({ activityLog: data })
      set((state) => ({ ui: { ...state.ui, isLoading: false } }))
    } catch (error) {
      set((state) => ({
        ui: { ...state.ui, isLoading: false, error: error.message }
      }))
    }
  }
}))

export default useStore
