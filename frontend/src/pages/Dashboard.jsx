import { useEffect, useState } from 'react'
import { Calendar, Thermometer } from 'lucide-react'
import useStore from '../store/useStore'
import MoistureGauge from '../components/dashboard/MoistureGauge'
import ActionButton from '../components/dashboard/ActionButton'
import PumpStatusCard from '../components/dashboard/PumpStatusCard'
import WeatherCard from '../components/dashboard/WeatherCard'
import LoadingSpinner from '../components/common/LoadingSpinner'
import { ConfirmModal } from '../components/common/Modal'
import { formatDate, formatTemperature } from '../utils/formatters'

const Dashboard = () => {
  const { dashboardData, pumpState, ui, fetchSensorData, controlPump } = useStore()
  const [showWaterConfirm, setShowWaterConfirm] = useState(false)
  const [isWatering, setIsWatering] = useState(false)

  useEffect(() => {
    fetchSensorData()
  }, [fetchSensorData])

  const handleWaterNow = () => {
    setShowWaterConfirm(true)
  }

  const confirmWatering = async () => {
    setIsWatering(true)
    await controlPump('on')
    setIsWatering(false)
    setShowWaterConfirm(false)
  }

  if (ui.isLoading && !dashboardData) {
    return <LoadingSpinner fullScreen size="xl" />
  }

  const moisture = dashboardData?.soilMoisture || 0
  const temperature = dashboardData?.temperature || 0
  const fieldName = dashboardData?.fieldName || 'My Field'

  return (
    <div className="min-h-full">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-4 py-4 md:px-6 safe-area-top">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-heading-lg font-bold text-gray-900">{fieldName}</h1>
            <div className="flex items-center gap-2 mt-1 text-caption text-gray-600">
              <Calendar className="h-4 w-4" />
              <span>{formatDate(new Date(), 'EEEE, MMM d')}</span>
            </div>
          </div>
          <div className="flex items-center gap-2 text-body-xl font-bold text-gray-900">
            <Thermometer className="h-6 w-6 text-danger" />
            {formatTemperature(temperature)}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="px-4 py-6 md:px-6 space-y-6 max-w-2xl mx-auto">
        {/* Moisture Gauge */}
        <div className="flex justify-center py-4">
          <MoistureGauge moisture={moisture} size="lg" />
        </div>

        {/* Action Button */}
        <ActionButton
          moisture={moisture}
          onClick={handleWaterNow}
          loading={pumpState.isWatering}
        />

        {/* Pump Status */}
        <PumpStatusCard
          status={pumpState.status}
          lastWatered={pumpState.lastWatered}
        />

        {/* Weather Forecast */}
        <div>
          <h2 className="text-body-xl font-bold text-gray-900 mb-3">Tomorrow's Weather</h2>
          <WeatherCard forecast={dashboardData?.weatherForecast} />
        </div>
      </div>

      {/* Water Confirmation Modal */}
      <ConfirmModal
        isOpen={showWaterConfirm}
        onClose={() => setShowWaterConfirm(false)}
        onConfirm={confirmWatering}
        title="Start Watering?"
        message="This will turn on the pump and start watering your field. The system will automatically stop after 30 minutes."
        confirmText="Start Watering"
        cancelText="Cancel"
        variant="water"
        loading={isWatering}
      />
    </div>
  )
}

export default Dashboard
