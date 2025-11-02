import { ChevronRight } from 'lucide-react'
import Card from '../common/Card'

const SettingButton = ({ icon: Icon, label, description, onClick, variant = 'default' }) => {
  const variantStyles = {
    default: 'text-gray-900',
    danger: 'text-danger',
    primary: 'text-primary'
  }

  return (
    <Card onClick={onClick} className="cursor-pointer">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3 flex-1">
          {Icon && (
            <div className="p-2 rounded-full bg-gray-100">
              <Icon className={`h-5 w-5 ${variantStyles[variant]}`} />
            </div>
          )}
          <div className="flex-1">
            <div className={`text-body font-medium ${variantStyles[variant]}`}>
              {label}
            </div>
            {description && (
              <div className="text-caption text-gray-600 mt-1">{description}</div>
            )}
          </div>
        </div>
        <ChevronRight className="h-5 w-5 text-gray-400 flex-shrink-0" />
      </div>
    </Card>
  )
}

export default SettingButton
