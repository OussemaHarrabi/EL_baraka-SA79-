import { useState } from 'react'
import Card from '../common/Card'

const SettingSlider = ({ icon: Icon, label, description, value, onChange, min = 0, max = 100, step = 1, unit = '%' }) => {
  const [localValue, setLocalValue] = useState(value)

  const handleChange = (e) => {
    setLocalValue(e.target.value)
  }

  const handleRelease = () => {
    onChange(localValue)
  }

  return (
    <Card>
      <div className="flex items-start gap-3">
        {Icon && (
          <div className="p-2 rounded-full bg-gray-100 flex-shrink-0">
            <Icon className="h-5 w-5 text-gray-600" />
          </div>
        )}
        <div className="flex-1">
          <div className="flex items-center justify-between mb-2">
            <label className="text-body font-medium text-gray-900">
              {label}
            </label>
            <span className="text-body-xl font-bold text-primary">
              {localValue}{unit}
            </span>
          </div>
          {description && (
            <p className="text-caption text-gray-600 mb-3">{description}</p>
          )}
          <input
            type="range"
            min={min}
            max={max}
            step={step}
            value={localValue}
            onChange={handleChange}
            onMouseUp={handleRelease}
            onTouchEnd={handleRelease}
            className="w-full h-3 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
            style={{
              background: `linear-gradient(to right, #10b981 0%, #10b981 ${((localValue - min) / (max - min)) * 100}%, #e5e7eb ${((localValue - min) / (max - min)) * 100}%, #e5e7eb 100%)`
            }}
          />
          <div className="flex justify-between text-caption text-gray-600 mt-1">
            <span>{min}{unit}</span>
            <span>{max}{unit}</span>
          </div>
        </div>
      </div>
    </Card>
  )
}

export default SettingSlider
