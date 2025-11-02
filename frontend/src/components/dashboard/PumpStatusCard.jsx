import { Power, Clock, AlertCircle } from 'lucide-react'
import Card from '../common/Card'
import { formatRelativeTime } from '../../utils/formatters'
import { cn } from '../../utils/cn'

const PumpStatusCard = ({ status, lastWatered, onClick }) => {
  const statusConfig = {
    on: {
      icon: Power,
      text: 'PUMP ON',
      color: 'text-water bg-water/10',
      iconColor: 'text-water'
    },
    off: {
      icon: Power,
      text: 'PUMP OFF',
      color: 'text-gray-600 bg-gray-100',
      iconColor: 'text-gray-600'
    },
    error: {
      icon: AlertCircle,
      text: 'PUMP ERROR',
      color: 'text-danger bg-danger/10',
      iconColor: 'text-danger'
    }
  }

  const config = statusConfig[status] || statusConfig.off
  const Icon = config.icon

  return (
    <Card onClick={onClick} className="cursor-pointer">
      <div className="flex items-center gap-4">
        {/* Icon */}
        <div className={cn('p-4 rounded-full', config.color)}>
          <Icon className={cn('h-8 w-8', config.iconColor)} />
        </div>

        {/* Content */}
        <div className="flex-1">
          <div className={cn('text-body-xl font-bold mb-1', config.iconColor)}>
            {config.text}
          </div>
          {lastWatered && status !== 'error' && (
            <div className="flex items-center gap-2 text-caption text-gray-600">
              <Clock className="h-4 w-4" />
              <span>Last watered {formatRelativeTime(lastWatered)}</span>
            </div>
          )}
          {status === 'error' && (
            <div className="text-caption text-danger">
              Check pump connection
            </div>
          )}
        </div>
      </div>
    </Card>
  )
}

export default PumpStatusCard
