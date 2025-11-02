import { cn } from '../../utils/cn'

const ActivityFilter = ({ activeFilter, onFilterChange }) => {
  const filters = [
    { value: 'all', label: 'All' },
    { value: 'watering', label: 'Watering' },
    { value: 'alert', label: 'Alerts' },
    { value: 'system', label: 'System' }
  ]

  return (
    <div className="flex gap-2 overflow-x-auto pb-2 px-4 md:px-6">
      {filters.map((filter) => (
        <button
          key={filter.value}
          onClick={() => onFilterChange(filter.value)}
          className={cn(
            'px-4 py-2 rounded-full text-body font-medium transition-all whitespace-nowrap',
            activeFilter === filter.value
              ? 'bg-primary text-white shadow-md'
              : 'bg-white text-gray-700 border-2 border-gray-300 hover:border-primary'
          )}
        >
          {filter.label}
        </button>
      ))}
    </div>
  )
}

export default ActivityFilter
