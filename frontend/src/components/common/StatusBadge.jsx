import { CheckCircle, AlertTriangle, AlertCircle, Droplet } from 'lucide-react'
import { cn } from '../../utils/cn'

const StatusBadge = ({ status, size = 'default', className }) => {
  const statusConfig = {
    good: {
      icon: CheckCircle,
      text: 'GOOD',
      color: 'bg-primary/10 text-primary border-primary/20'
    },
    warning: {
      icon: AlertTriangle,
      text: 'ATTENTION',
      color: 'bg-warning/10 text-warning border-warning/20'
    },
    danger: {
      icon: AlertCircle,
      text: 'URGENT',
      color: 'bg-danger/10 text-danger border-danger/20'
    },
    water: {
      icon: Droplet,
      text: 'WATERING',
      color: 'bg-water/10 text-water border-water/20'
    }
  }

  const sizes = {
    sm: 'px-2 py-1 text-caption',
    default: 'px-3 py-2 text-body',
    lg: 'px-4 py-3 text-body-xl'
  }

  const config = statusConfig[status] || statusConfig.good
  const Icon = config.icon

  return (
    <div
      className={cn(
        'inline-flex items-center gap-2 rounded-full border-2 font-medium',
        config.color,
        sizes[size],
        className
      )}
    >
      <Icon className="h-4 w-4" />
      <span>{config.text}</span>
    </div>
  )
}

export default StatusBadge
