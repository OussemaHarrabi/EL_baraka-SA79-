// Color system
export const COLORS = {
  PRIMARY: '#10b981',
  WARNING: '#f59e0b',
  DANGER: '#ef4444',
  WATER: '#3b82f6',
  NEUTRAL: '#6b7280',
  BACKGROUND: '#f9fafb',
  TEXT_PRIMARY: '#111827',
  TEXT_SECONDARY: '#6b7280'
}

// Moisture status thresholds
export const MOISTURE_THRESHOLDS = {
  VERY_DRY: 30,
  DRY: 60,
  OPTIMAL_MIN: 50,
  OPTIMAL_MAX: 70
}

// Moisture status types
export const MOISTURE_STATUS = {
  VERY_DRY: 'very_dry',
  DRY: 'dry',
  GOOD: 'good',
  WET: 'wet'
}

// Pump status types
export const PUMP_STATUS = {
  ON: 'on',
  OFF: 'off',
  ERROR: 'error'
}

// Activity types
export const ACTIVITY_TYPES = {
  WATERING: 'watering',
  ALERT: 'alert',
  SYSTEM: 'system',
  SCHEDULE: 'schedule'
}

// Crop types
export const CROP_TYPES = [
  { value: 'tomatoes', label: 'Tomatoes' },
  { value: 'onions', label: 'Onions' },
  { value: 'mint', label: 'Mint' },
  { value: 'peppers', label: 'Peppers' },
  { value: 'other', label: 'Other' }
]

// Weather conditions
export const WEATHER_CONDITIONS = {
  SUNNY: 'sunny',
  PARTLY_CLOUDY: 'partly_cloudy',
  CLOUDY: 'cloudy',
  RAINY: 'rainy',
  STORMY: 'stormy'
}

// Time periods for charts
export const TIME_PERIODS = {
  TODAY: 'today',
  WEEK: '7days',
  MONTH: '30days'
}

// Navigation routes
export const ROUTES = {
  DASHBOARD: '/',
  MONITOR: '/monitor',
  SCHEDULE: '/schedule',
  SETTINGS: '/settings',
  ACTIVITY: '/activity'
}

// Touch target minimum size (px)
export const MIN_TOUCH_SIZE = 48

// API endpoints (mock for now)
export const API_ENDPOINTS = {
  SENSOR_LATEST: '/api/v1/sensor/latest',
  SENSOR_HISTORY: '/api/v1/sensor/history',
  PUMP_STATUS: '/api/v1/pump/status',
  PUMP_CONTROL: '/api/v1/pump/control',
  SCHEDULE_RECOMMENDATION: '/api/v1/schedule/recommendation',
  SCHEDULE_UPCOMING: '/api/v1/schedule/upcoming',
  SCHEDULE_UPDATE: '/api/v1/schedule/update',
  SETTINGS: '/api/v1/settings',
  ACTIVITY: '/api/v1/activity',
  WEATHER: '/api/v1/weather/forecast'
}

// Confidence levels
export const CONFIDENCE_LEVELS = {
  HIGH: 'high',
  MEDIUM: 'medium',
  LOW: 'low'
}

// Crop health status
export const CROP_HEALTH = {
  EXCELLENT: 'excellent',
  HEALTHY: 'healthy',
  ATTENTION: 'attention',
  POOR: 'poor'
}
