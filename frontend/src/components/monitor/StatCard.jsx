import Card from '../common/Card'
import { cn } from '../../utils/cn'

const StatCard = ({ icon: Icon, value, unit, label, trend, className }) => {
  return (
    <Card className={cn('text-center', className)}>
      {Icon && (
        <div className="flex justify-center mb-3">
          <div className="p-3 rounded-full bg-primary/10">
            <Icon className="h-6 w-6 text-primary" />
          </div>
        </div>
      )}
      <div className="text-heading-xl font-bold text-gray-900 mb-1">
        {value}
        {unit && <span className="text-body-xl text-gray-600 ml-1">{unit}</span>}
      </div>
      <div className="text-caption text-gray-600">{label}</div>
      {trend && (
        <div className={cn(
          'text-caption font-medium mt-2',
          trend.direction === 'up' ? 'text-primary' : 'text-danger'
        )}>
          {trend.direction === 'up' ? '↑' : '↓'} {trend.value}
        </div>
      )}
    </Card>
  )
}

export default StatCard
