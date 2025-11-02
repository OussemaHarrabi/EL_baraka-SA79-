import { formatDistanceToNow, format, parseISO } from 'date-fns'

/**
 * Format a date to relative time (e.g., "2 hours ago")
 */
export const formatRelativeTime = (dateString) => {
  if (!dateString) return 'Never'
  try {
    const date = typeof dateString === 'string' ? parseISO(dateString) : dateString
    return formatDistanceToNow(date, { addSuffix: true })
  } catch (error) {
    return 'Invalid date'
  }
}

/**
 * Format a date to a readable format
 */
export const formatDate = (dateString, formatString = 'PPP') => {
  if (!dateString) return ''
  try {
    const date = typeof dateString === 'string' ? parseISO(dateString) : dateString
    return format(date, formatString)
  } catch (error) {
    return 'Invalid date'
  }
}

/**
 * Format time only
 */
export const formatTime = (dateString) => {
  return formatDate(dateString, 'HH:mm')
}

/**
 * Format moisture percentage
 */
export const formatMoisture = (value) => {
  if (value === null || value === undefined) return '--'
  return `${Math.round(value)}%`
}

/**
 * Format temperature
 */
export const formatTemperature = (value, unit = '°C') => {
  if (value === null || value === undefined) return '--'
  return `${Math.round(value)}${unit}`
}

/**
 * Format water volume
 */
export const formatWaterVolume = (liters) => {
  if (liters === null || liters === undefined) return '--'
  if (liters >= 1000) {
    return `${(liters / 1000).toFixed(1)} m³`
  }
  return `${Math.round(liters)} L`
}

/**
 * Format duration in minutes
 */
export const formatDuration = (minutes) => {
  if (minutes === null || minutes === undefined) return '--'
  if (minutes < 60) {
    return `${minutes} min`
  }
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  return mins > 0 ? `${hours}h ${mins}min` : `${hours}h`
}

/**
 * Format field size
 */
export const formatFieldSize = (hectares) => {
  if (hectares === null || hectares === undefined) return '--'
  return `${hectares.toFixed(2)} ha`
}

/**
 * Get moisture status text
 */
export const getMoistureStatusText = (moisture) => {
  if (moisture < 30) return 'VERY DRY'
  if (moisture < 60) return 'DRY'
  if (moisture < 80) return 'GOOD'
  return 'WET'
}

/**
 * Get moisture status color
 */
export const getMoistureStatusColor = (moisture) => {
  if (moisture < 30) return 'danger'
  if (moisture < 60) return 'warning'
  if (moisture < 80) return 'primary'
  return 'water'
}

/**
 * Get crop health emoji
 */
export const getCropHealthEmoji = (health) => {
  const emojis = {
    excellent: '🌟',
    healthy: '✅',
    attention: '⚠️',
    poor: '❌'
  }
  return emojis[health] || '❓'
}

/**
 * Get weather emoji
 */
export const getWeatherEmoji = (condition) => {
  const emojis = {
    sunny: '☀️',
    partly_cloudy: '⛅',
    cloudy: '☁️',
    rainy: '🌧️',
    stormy: '⛈️'
  }
  return emojis[condition] || '🌤️'
}

/**
 * Format phone number for Tunisia
 */
export const formatPhoneNumber = (phone) => {
  if (!phone) return ''
  // Remove all non-digits
  const digits = phone.replace(/\D/g, '')
  // Format as +216 XX XXX XXX
  if (digits.length >= 11) {
    return `+${digits.slice(0, 3)} ${digits.slice(3, 5)} ${digits.slice(5, 8)} ${digits.slice(8, 11)}`
  }
  return phone
}

/**
 * Truncate text with ellipsis
 */
export const truncateText = (text, maxLength = 50) => {
  if (!text || text.length <= maxLength) return text
  return text.slice(0, maxLength) + '...'
}

/**
 * Format percentage
 */
export const formatPercentage = (value) => {
  if (value === null || value === undefined) return '--'
  return `${Math.round(value)}%`
}
