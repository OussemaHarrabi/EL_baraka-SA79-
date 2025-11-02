import { useEffect, useState } from 'react'
import useStore from '../store/useStore'
import PageHeader from '../components/layout/PageHeader'
import AIRecommendationCard from '../components/schedule/AIRecommendationCard'
import ScheduleTimelineItem from '../components/schedule/ScheduleTimelineItem'
import SmartModeToggle from '../components/schedule/SmartModeToggle'
import LoadingSpinner from '../components/common/LoadingSpinner'
import { ConfirmModal } from '../components/common/Modal'

const Schedule = () => {
  const { schedule, ui, fetchSchedule, toggleSmartMode, showToast } = useStore()
  const [showSmartModeConfirm, setShowSmartModeConfirm] = useState(false)

  useEffect(() => {
    fetchSchedule()
  }, [fetchSchedule])

  const handleAcceptRecommendation = () => {
    showToast({
      type: 'success',
      message: 'Watering scheduled successfully!'
    })
  }

  const handleDismissRecommendation = () => {
    showToast({
      type: 'info',
      message: 'Recommendation dismissed'
    })
  }

  const handleToggleSmartMode = () => {
    if (schedule.smartMode) {
      setShowSmartModeConfirm(true)
    } else {
      toggleSmartMode()
    }
  }

  const confirmToggleSmartMode = () => {
    toggleSmartMode()
    setShowSmartModeConfirm(false)
  }

  if (ui.isLoading && !schedule.recommendation) {
    return <LoadingSpinner fullScreen size="xl" />
  }

  return (
    <div className="min-h-full">
      <PageHeader title="🧠 Smart Schedule" />

      <div className="px-4 py-6 md:px-6 space-y-6 max-w-2xl mx-auto">
        {/* AI Recommendation */}
        {schedule.smartMode && schedule.recommendation && (
          <AIRecommendationCard
            recommendation={schedule.recommendation}
            onAccept={handleAcceptRecommendation}
            onDismiss={handleDismissRecommendation}
          />
        )}

        {/* Upcoming Schedule */}
        <div>
          <h2 className="text-body-xl font-bold text-gray-900 mb-4">Next 3 Days</h2>
          <div className="space-y-3">
            {schedule.upcomingEvents?.map((event, index) => (
              <ScheduleTimelineItem key={index} schedule={event} />
            ))}
          </div>
        </div>

        {/* Smart Mode Toggle */}
        <div>
          <h2 className="text-body-xl font-bold text-gray-900 mb-4">Mode Settings</h2>
          <SmartModeToggle
            enabled={schedule.smartMode}
            onChange={handleToggleSmartMode}
          />
          {!schedule.smartMode && (
            <p className="mt-3 text-caption text-warning bg-warning/10 p-3 rounded-lg">
              ⚠️ Manual mode disables AI recommendations. You'll need to control watering yourself.
            </p>
          )}
        </div>
      </div>

      {/* Smart Mode Confirmation Modal */}
      <ConfirmModal
        isOpen={showSmartModeConfirm}
        onClose={() => setShowSmartModeConfirm(false)}
        onConfirm={confirmToggleSmartMode}
        title="Disable Smart Mode?"
        message="This will turn off AI recommendations and you'll need to manually control watering. You can re-enable it anytime."
        confirmText="Disable"
        cancelText="Keep Smart Mode"
        variant="warning"
      />
    </div>
  )
}

export default Schedule
