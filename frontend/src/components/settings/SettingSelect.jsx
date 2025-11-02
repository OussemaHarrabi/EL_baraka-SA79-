import Card from '../common/Card'
import { ChevronDown } from 'lucide-react'

const SettingSelect = ({ icon: Icon, label, value, onChange, options, disabled }) => {
  return (
    <Card>
      <div className="flex items-start gap-3">
        {Icon && (
          <div className="p-2 rounded-full bg-gray-100 flex-shrink-0">
            <Icon className="h-5 w-5 text-gray-600" />
          </div>
        )}
        <div className="flex-1">
          <label className="block text-body font-medium text-gray-900 mb-2">
            {label}
          </label>
          <div className="relative">
            <select
              value={value}
              onChange={(e) => onChange(e.target.value)}
              disabled={disabled}
              className="w-full px-4 py-3 pr-10 text-body border-2 border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed appearance-none bg-white transition-colors min-h-touch"
            >
              {options.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
            <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400 pointer-events-none" />
          </div>
        </div>
      </div>
    </Card>
  )
}

export default SettingSelect
