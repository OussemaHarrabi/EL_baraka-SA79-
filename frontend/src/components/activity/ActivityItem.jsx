import { useState } from 'react'
import { Droplet, AlertTriangle, Settings, Calendar, ChevronDown, ChevronUp } from 'lucide-react'
import Card from '../common/Card'
import { formatRelativeTime } from '../../utils/formatters'
import { cn } from '../../utils/cn'

const ActivityItem = ({ activity }) => {
  const [isExpanded, setIsExpanded] = useState(false)

  const icons = {
    watering: Droplet,
    alert: AlertTriangle,
    system: Settings,
    schedule: Calendar
  }

  const colors = {
    watering: 'text-water bg-water/10',
    alert: 'text-warning bg-warning/10',
    system: 'text-gray-600 bg-gray-100',
    schedule: 'text-primary bg-primary/10'
  }

  const Icon = icons[activity.type] || Settings
  const colorClass = colors[activity.type] || colors.system

  return (
    <Card onClick={() => setIsExpanded(!isExpanded)} className="cursor-pointer">
      <div className="flex items-start gap-3">
        {/* Icon */}
        <div className={cn('p-3 rounded-full flex-shrink-0', colorClass)}>
          <Icon className="h-5 w-5" />
        </div>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-2 mb-1">
            <h3 className="text-body font-bold text-gray-900">{activity.title}</h3>
            {isExpanded ? (
              <ChevronUp className="h-5 w-5 text-gray-400 flex-shrink-0" />
            ) : (
              <ChevronDown className="h-5 w-5 text-gray-400 flex-shrink-0" />
            )}
          </div>
          <p className="text-caption text-gray-600">
            {formatRelativeTime(activity.timestamp)}
          </p>

          {/* Expanded details */}
          {isExpanded && activity.details && (
            <div className="mt-3 pt-3 border-t border-gray-200">
              <p className="text-body text-gray-700">{activity.details}</p>
            </div>
          )}
        </div>
      </div>
    </Card>
  )
}

export default ActivityItem
