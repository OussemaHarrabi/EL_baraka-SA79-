import { Droplet, Check, Clock } from 'lucide-react'
import Card from '../common/Card'
import { formatDuration, getWeatherEmoji, formatTemperature } from '../../utils/formatters'
import { cn } from '../../utils/cn'

const ScheduleTimelineItem = ({ schedule, onClick }) => {
  const { day, action, time, duration, reason, weather, temp } = schedule

  const isWatering = action === 'water'

  return (
    <Card onClick={onClick} className="cursor-pointer">
      <div className="flex items-start gap-4">
        {/* Icon */}
        <div
          className={cn(
            'p-3 rounded-full flex-shrink-0',
            isWatering ? 'bg-water/10' : 'bg-primary/10'
          )}
        >
          {isWatering ? (
            <Droplet className="h-6 w-6 text-water" />
          ) : (
            <Check className="h-6 w-6 text-primary" />
          )}
        </div>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-body-xl font-bold text-gray-900">{day}</h3>
            <div className="flex items-center gap-2 text-body text-gray-600">
              <span className="text-2xl">{getWeatherEmoji(weather)}</span>
              <span>{formatTemperature(temp)}</span>
            </div>
          </div>

          {isWatering ? (
            <div className="space-y-1">
              <div className="flex items-center gap-2 text-body text-water font-medium">
                <Clock className="h-4 w-4" />
                <span>{time} • {formatDuration(duration)}</span>
              </div>
            </div>
          ) : (
            <div className="text-body text-gray-600">
              {reason || 'No watering needed'}
            </div>
          )}
        </div>
      </div>
    </Card>
  )
}

export default ScheduleTimelineItem
