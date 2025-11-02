import { useEffect, useState } from 'react'
import { Droplets, Droplet, Calendar } from 'lucide-react'
import useStore from '../store/useStore'
import PageHeader from '../components/layout/PageHeader'
import Card from '../components/common/Card'
import MoistureLineChart from '../components/monitor/MoistureLineChart'
import WaterUsageBarChart from '../components/monitor/WaterUsageBarChart'
import StatCard from '../components/monitor/StatCard'
import ConditionsCard from '../components/monitor/ConditionsCard'
import LoadingSpinner from '../components/common/LoadingSpinner'
import { cn } from '../utils/cn'
import { formatWaterVolume } from '../utils/formatters'

const Monitor = () => {
  const { monitorData, ui, fetchMonitorData } = useStore()
  const [timePeriod, setTimePeriod] = useState('today')

  useEffect(() => {
    fetchMonitorData(timePeriod)
  }, [fetchMonitorData, timePeriod])

  const periods = [
    { value: 'today', label: 'Today' },
    { value: '7days', label: '7 Days' },
    { value: '30days', label: '30 Days' }
  ]

  if (ui.isLoading && !monitorData) {
    return <LoadingSpinner fullScreen size="xl" />
  }

  return (
    <div className="min-h-full">
      <PageHeader title="Field Monitor" />

      <div className="px-4 py-6 md:px-6 space-y-6 max-w-6xl mx-auto">
        {/* Time Range Selector */}
        <div className="flex gap-2 overflow-x-auto pb-2">
          {periods.map((period) => (
            <button
              key={period.value}
              onClick={() => setTimePeriod(period.value)}
              className={cn(
                'px-6 py-3 rounded-full text-body font-medium transition-all whitespace-nowrap min-h-touch',
                timePeriod === period.value
                  ? 'bg-primary text-white shadow-md'
                  : 'bg-white text-gray-700 border-2 border-gray-300 hover:border-primary'
              )}
            >
              {period.label}
            </button>
          ))}
        </div>

        {/* Moisture Chart */}
        <Card>
          <h3 className="text-body-xl font-bold text-gray-900 mb-4">Soil Moisture Trend</h3>
          <MoistureLineChart data={monitorData?.moistureHistory} />
        </Card>

        {/* Water Usage Chart */}
        <Card>
          <h3 className="text-body-xl font-bold text-gray-900 mb-4">Water Usage (Last 7 Days)</h3>
          <WaterUsageBarChart data={monitorData?.waterUsage} />
        </Card>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <StatCard
            icon={Droplets}
            value={monitorData?.stats?.avgMoisture || 0}
            unit="%"
            label="Average Moisture"
          />
          <StatCard
            icon={Droplet}
            value={formatWaterVolume(monitorData?.stats?.totalWaterUsed || 0)}
            label="Total Water Used"
          />
          <StatCard
            icon={Calendar}
            value={monitorData?.stats?.daysSinceWatering || 0}
            label="Days Since Watering"
          />
        </div>

        {/* Current Conditions */}
        <ConditionsCard conditions={monitorData?.currentConditions} />
      </div>
    </div>
  )
}

export default Monitor
