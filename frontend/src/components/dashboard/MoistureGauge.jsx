import { cn } from '../../utils/cn'
import { getMoistureStatusColor, getMoistureStatusText } from '../../utils/formatters'

const MoistureGauge = ({ moisture, size = 'default' }) => {
  const percentage = moisture || 0
  const statusColor = getMoistureStatusColor(percentage)
  const statusText = getMoistureStatusText(percentage)

  const sizes = {
    sm: 'w-32 h-32',
    default: 'w-48 h-48',
    lg: 'w-64 h-64'
  }

  const colorClasses = {
    danger: 'text-danger',
    warning: 'text-warning',
    primary: 'text-primary',
    water: 'text-water'
  }

  const strokeColorClasses = {
    danger: 'stroke-danger',
    warning: 'stroke-warning',
    primary: 'stroke-primary',
    water: 'stroke-water'
  }

  // Calculate circle properties
  const radius = 80
  const circumference = 2 * Math.PI * radius
  const strokeDashoffset = circumference - (percentage / 100) * circumference

  return (
    <div className="flex flex-col items-center gap-4">
      {/* Circular gauge */}
      <div className={cn('relative', sizes[size])}>
        <svg className="w-full h-full transform -rotate-90" viewBox="0 0 200 200">
          {/* Background circle */}
          <circle
            cx="100"
            cy="100"
            r={radius}
            fill="none"
            stroke="#e5e7eb"
            strokeWidth="16"
          />
          {/* Progress circle */}
          <circle
            cx="100"
            cy="100"
            r={radius}
            fill="none"
            className={strokeColorClasses[statusColor]}
            strokeWidth="16"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            style={{
              transition: 'stroke-dashoffset 0.5s ease-in-out'
            }}
          />
        </svg>

        {/* Center content */}
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <div className={cn('text-5xl font-bold', colorClasses[statusColor])}>
            {percentage}%
          </div>
          <div className="text-caption text-gray-600 mt-1">Moisture</div>
        </div>
      </div>

      {/* Status text */}
      <div
        className={cn(
          'px-6 py-3 rounded-full text-body-xl font-bold',
          statusColor === 'danger' && 'bg-danger/10 text-danger',
          statusColor === 'warning' && 'bg-warning/10 text-warning',
          statusColor === 'primary' && 'bg-primary/10 text-primary',
          statusColor === 'water' && 'bg-water/10 text-water'
        )}
      >
        {statusText}
      </div>
    </div>
  )
}

export default MoistureGauge
