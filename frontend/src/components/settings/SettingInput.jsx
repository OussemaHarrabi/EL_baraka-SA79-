import Card from '../common/Card'

const SettingInput = ({ icon: Icon, label, type = 'text', value, onChange, placeholder, disabled }) => {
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
          <input
            type={type}
            value={value}
            onChange={(e) => onChange(e.target.value)}
            placeholder={placeholder}
            disabled={disabled}
            className="w-full px-4 py-3 text-body border-2 border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed transition-colors min-h-touch"
          />
        </div>
      </div>
    </Card>
  )
}

export default SettingInput
