// Mock data for development
export const mockDashboardData = {
  soilMoisture: 35,
  status: 'dry',
  pumpStatus: 'off',
  lastWatered: '2025-10-31T14:30:00Z',
  temperature: 28,
  weatherForecast: {
    tomorrow: {
      condition: 'sunny',
      tempHigh: 32,
      tempLow: 18,
      rainProbability: 10
    }
  },
  fieldName: 'My Tomato Field'
}

export const mockMonitorData = {
  moistureHistory: [
    { timestamp: '2025-11-01T00:00:00Z', value: 52 },
    { timestamp: '2025-11-01T02:00:00Z', value: 50 },
    { timestamp: '2025-11-01T04:00:00Z', value: 48 },
    { timestamp: '2025-11-01T06:00:00Z', value: 45 },
    { timestamp: '2025-11-01T08:00:00Z', value: 42 },
    { timestamp: '2025-11-01T10:00:00Z', value: 38 },
    { timestamp: '2025-11-01T12:00:00Z', value: 35 },
    { timestamp: '2025-11-01T14:00:00Z', value: 33 },
    { timestamp: '2025-11-01T16:00:00Z', value: 31 },
    { timestamp: '2025-11-01T18:00:00Z', value: 28 }
  ],
  waterUsage: [
    { day: 'Mon', liters: 120 },
    { day: 'Tue', liters: 0 },
    { day: 'Wed', liters: 150 },
    { day: 'Thu', liters: 100 },
    { day: 'Fri', liters: 0 },
    { day: 'Sat', liters: 130 },
    { day: 'Sun', liters: 0 }
  ],
  stats: {
    avgMoisture: 42,
    totalWaterUsed: 500,
    daysSinceWatering: 1
  },
  currentConditions: {
    temperature: 28,
    humidity: 45,
    soilType: 'Clay-Loam',
    cropHealth: 'healthy'
  }
}

export const mockScheduleData = {
  aiRecommendation: {
    action: 'water',
    time: '18:00',
    date: '2025-11-01',
    duration: 30,
    reasoning: 'Your tomatoes need water, and evening reduces evaporation',
    confidence: 'high',
    cropType: 'tomatoes'
  },
  upcomingSchedule: [
    {
      day: 'TODAY',
      date: '2025-11-01',
      action: 'water',
      time: '18:00',
      duration: 30,
      weather: 'sunny',
      temp: 28
    },
    {
      day: 'TOMORROW',
      date: '2025-11-02',
      action: 'skip',
      reason: 'Rain expected',
      weather: 'rainy',
      temp: 22
    },
    {
      day: 'SUNDAY',
      date: '2025-11-03',
      action: 'water',
      time: '07:00',
      duration: 20,
      weather: 'partly_cloudy',
      temp: 25
    }
  ],
  smartMode: true
}

export const mockSettingsData = {
  notifications: {
    sms: true,
    lowMoisture: true,
    pumpProblems: true,
    dailySummary: false,
    phoneNumber: '+216 96 749 579'
  },
  farmDetails: {
    cropType: 'tomatoes',
    fieldSize: 0.5,
    fieldName: 'My Tomato Field',
    location: 'Zaghouan, Tunisia'
  },
  thresholds: {
    lowMoisture: 30,
    optimalMin: 50,
    optimalMax: 70
  },
  system: {
    manualMode: false,
    emergencyContact: '+216 XX XXX XXX',
    pumpConnected: true,
    darkMode: false
  },
  app: {
    version: '2.0.0',
    lastSync: '2025-11-01T15:30:00Z'
  }
}

export const mockActivityLog = [
  {
    id: 1,
    type: 'watering',
    title: 'Watering Completed',
    timestamp: '2025-11-01T18:30:00Z',
    details: 'Duration: 30 minutes | Amount: 150 liters | Triggered by: Smart Schedule',
    icon: 'droplet',
    color: 'blue'
  },
  {
    id: 2,
    type: 'alert',
    title: 'Low Moisture Alert',
    timestamp: '2025-11-01T14:00:00Z',
    details: 'Soil moisture dropped to 28% | SMS sent to +216 96 749 579',
    icon: 'alert-triangle',
    color: 'amber'
  },
  {
    id: 3,
    type: 'system',
    title: 'Pump Maintenance Check',
    timestamp: '2025-10-31T20:00:00Z',
    details: 'All systems operational | Next check: Nov 7',
    icon: 'settings',
    color: 'gray'
  },
  {
    id: 4,
    type: 'watering',
    title: 'Watering Started',
    timestamp: '2025-10-31T18:00:00Z',
    details: 'Duration: 25 minutes | Triggered by: Manual',
    icon: 'droplet',
    color: 'blue'
  },
  {
    id: 5,
    type: 'schedule',
    title: 'Smart Schedule Updated',
    timestamp: '2025-10-31T06:00:00Z',
    details: 'AI adjusted watering time based on weather forecast',
    icon: 'calendar',
    color: 'green'
  },
  {
    id: 6,
    type: 'system',
    title: 'Sensor Calibration',
    timestamp: '2025-10-30T10:00:00Z',
    details: 'Moisture sensor calibrated successfully',
    icon: 'activity',
    color: 'gray'
  },
  {
    id: 7,
    type: 'alert',
    title: 'High Temperature Alert',
    timestamp: '2025-10-30T14:30:00Z',
    details: 'Temperature reached 35°C | Consider additional watering',
    icon: 'thermometer',
    color: 'amber'
  },
  {
    id: 8,
    type: 'watering',
    title: 'Watering Completed',
    timestamp: '2025-10-29T19:00:00Z',
    details: 'Duration: 35 minutes | Amount: 175 liters | Triggered by: Smart Schedule',
    icon: 'droplet',
    color: 'blue'
  }
]

// Simulate API delay
export const delay = (ms = 500) => new Promise(resolve => setTimeout(resolve, ms))
