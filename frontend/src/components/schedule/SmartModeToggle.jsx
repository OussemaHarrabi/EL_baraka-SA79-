import { Brain, User } from 'lucide-react'
import Card from '../common/Card'
import { cn } from '../../utils/cn'

const SmartModeToggle = ({ enabled, onChange, disabled }) => {
  return (
    <Card>
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3 flex-1">
          <div className={cn(
            'p-3 rounded-full',
            enabled ? 'bg-primary/10' : 'bg-gray-100'
          )}>
            {enabled ? (
              <Brain className="h-6 w-6 text-primary" />
            ) : (
              <User className="h-6 w-6 text-gray-600" />
            )}
          </div>
          <div className="flex-1">
            <h3 className="text-body-xl font-bold text-gray-900">
              {enabled ? 'Smart Mode' : 'Manual Mode'}
            </h3>
            <p className="text-caption text-gray-600 mt-1">
              {enabled
                ? 'AI automatically schedules watering'
                : 'You control watering manually'}
            </p>
          </div>
        </div>

        {/* Toggle Switch */}
        <button
          onClick={onChange}
          disabled={disabled}
          className={cn(
            'relative inline-flex h-12 w-20 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed',
            enabled ? 'bg-primary' : 'bg-gray-300'
          )}
          role="switch"
          aria-checked={enabled}
          aria-label="Toggle smart mode"
        >
          <span
            className={cn(
              'pointer-events-none inline-block h-11 w-11 transform rounded-full bg-white shadow-lg ring-0 transition duration-200 ease-in-out',
              enabled ? 'translate-x-8' : 'translate-x-0'
            )}
          />
        </button>
      </div>
    </Card>
  )
}

export default SmartModeToggle
