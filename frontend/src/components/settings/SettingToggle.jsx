import Card from '../common/Card'
import { cn } from '../../utils/cn'

const SettingToggle = ({ icon: Icon, label, description, enabled, onChange, disabled }) => {
  return (
    <Card>
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3 flex-1">
          {Icon && (
            <div className="p-2 rounded-full bg-gray-100">
              <Icon className="h-5 w-5 text-gray-600" />
            </div>
          )}
          <div className="flex-1">
            <div className="text-body font-medium text-gray-900">{label}</div>
            {description && (
              <div className="text-caption text-gray-600 mt-1">{description}</div>
            )}
          </div>
        </div>

        {/* Toggle Switch */}
        <button
          onClick={onChange}
          disabled={disabled}
          className={cn(
            'relative inline-flex h-8 w-14 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed',
            enabled ? 'bg-primary' : 'bg-gray-300'
          )}
          role="switch"
          aria-checked={enabled}
          aria-label={`Toggle ${label}`}
        >
          <span
            className={cn(
              'pointer-events-none inline-block h-7 w-7 transform rounded-full bg-white shadow-lg ring-0 transition duration-200 ease-in-out',
              enabled ? 'translate-x-6' : 'translate-x-0'
            )}
          />
        </button>
      </div>
    </Card>
  )
}

export default SettingToggle
