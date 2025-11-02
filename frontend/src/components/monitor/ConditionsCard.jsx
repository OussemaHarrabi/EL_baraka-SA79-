import { Thermometer, Droplets, Layers, Sprout } from 'lucide-react'
import Card from '../common/Card'
import { formatTemperature, getCropHealthEmoji } from '../../utils/formatters'

const ConditionsCard = ({ conditions }) => {
  if (!conditions) return null

  const { temperature, humidity, soilType, cropHealth } = conditions

  const items = [
    {
      icon: Thermometer,
      label: 'Temperature',
      value: formatTemperature(temperature),
      color: 'text-danger'
    },
    {
      icon: Droplets,
      label: 'Humidity',
      value: `${humidity}%`,
      color: 'text-water'
    },
    {
      icon: Layers,
      label: 'Soil Type',
      value: soilType,
      color: 'text-warning'
    },
    {
      icon: Sprout,
      label: 'Crop Health',
      value: `${getCropHealthEmoji(cropHealth)} ${cropHealth}`,
      color: 'text-primary'
    }
  ]

  return (
    <Card>
      <h3 className="text-body-xl font-bold text-gray-900 mb-4">Current Conditions</h3>
      <div className="space-y-3">
        {items.map((item, index) => {
          const Icon = item.icon
          return (
            <div key={index} className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <Icon className={`h-5 w-5 ${item.color}`} />
                <span className="text-body text-gray-700">{item.label}</span>
              </div>
              <span className="text-body font-bold text-gray-900">{item.value}</span>
            </div>
          )
        })}
      </div>
    </Card>
  )
}

export default ConditionsCard
