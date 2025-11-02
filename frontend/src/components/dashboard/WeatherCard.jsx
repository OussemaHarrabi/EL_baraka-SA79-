import { Cloud, CloudRain, Sun, CloudDrizzle } from 'lucide-react'
import Card from '../common/Card'
import { formatTemperature, getWeatherEmoji } from '../../utils/formatters'

const WeatherCard = ({ forecast }) => {
  if (!forecast || !forecast.tomorrow) return null

  const { condition, tempHigh, tempLow, rainProbability } = forecast.tomorrow

  const weatherIcons = {
    sunny: Sun,
    partly_cloudy: Cloud,
    cloudy: Cloud,
    rainy: CloudRain,
    stormy: CloudDrizzle
  }

  const WeatherIcon = weatherIcons[condition] || Sun

  return (
    <Card>
      <div className="flex items-center justify-between">
        {/* Left side */}
        <div>
          <div className="text-caption text-gray-600 mb-1">Tomorrow</div>
          <div className="flex items-center gap-2 mb-2">
            <WeatherIcon className="h-8 w-8 text-water" />
            <span className="text-heading-lg">{getWeatherEmoji(condition)}</span>
          </div>
          <div className="text-body text-gray-700">
            {formatTemperature(tempHigh)} / {formatTemperature(tempLow)}
          </div>
        </div>

        {/* Right side - Rain probability */}
        <div className="text-center">
          <div className="text-caption text-gray-600 mb-1">Rain</div>
          <div className="text-heading-lg text-water font-bold">
            {rainProbability}%
          </div>
        </div>
      </div>
    </Card>
  )
}

export default WeatherCard
