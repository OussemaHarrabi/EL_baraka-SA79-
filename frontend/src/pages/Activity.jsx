import { useEffect, useState } from 'react'
import { ScrollText } from 'lucide-react'
import useStore from '../store/useStore'
import PageHeader from '../components/layout/PageHeader'
import ActivityFilter from '../components/activity/ActivityFilter'
import ActivityItem from '../components/activity/ActivityItem'
import DateDivider from '../components/activity/DateDivider'
import EmptyState from '../components/common/EmptyState'
import LoadingSpinner from '../components/common/LoadingSpinner'
import { formatDate, parseISO } from 'date-fns'
import { isToday, isYesterday, isThisWeek } from 'date-fns'

const Activity = () => {
  const { activityLog, ui, fetchActivityLog } = useStore()
  const [activeFilter, setActiveFilter] = useState('all')

  useEffect(() => {
    fetchActivityLog({ type: activeFilter })
  }, [fetchActivityLog, activeFilter])

  const handleFilterChange = (filter) => {
    setActiveFilter(filter)
  }

  // Group activities by date
  const groupedActivities = activityLog.reduce((groups, activity) => {
    const date = parseISO(activity.timestamp)
    let groupKey

    if (isToday(date)) {
      groupKey = 'Today'
    } else if (isYesterday(date)) {
      groupKey = 'Yesterday'
    } else if (isThisWeek(date)) {
      groupKey = 'This Week'
    } else {
      groupKey = formatDate(date, 'MMM d, yyyy')
    }

    if (!groups[groupKey]) {
      groups[groupKey] = []
    }
    groups[groupKey].push(activity)
    return groups
  }, {})

  if (ui.isLoading && activityLog.length === 0) {
    return <LoadingSpinner fullScreen size="xl" />
  }

  return (
    <div className="min-h-full">
      <PageHeader title="📜 Activity Log" />

      {/* Filter */}
      <div className="py-4 bg-white border-b border-gray-200">
        <ActivityFilter
          activeFilter={activeFilter}
          onFilterChange={handleFilterChange}
        />
      </div>

      {/* Activity List */}
      <div className="py-6">
        {activityLog.length === 0 ? (
          <EmptyState
            icon={ScrollText}
            title="No Activity Yet"
            description="Your irrigation activity will appear here"
          />
        ) : (
          <div className="space-y-4">
            {Object.entries(groupedActivities).map(([date, activities]) => (
              <div key={date}>
                <DateDivider date={date} />
                <div className="px-4 md:px-6 space-y-3 mt-3">
                  {activities.map((activity) => (
                    <ActivityItem key={activity.id} activity={activity} />
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default Activity
