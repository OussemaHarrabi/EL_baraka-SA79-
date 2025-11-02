const DateDivider = ({ date }) => {
  return (
    <div className="flex items-center gap-3 px-4 md:px-6 py-2">
      <div className="text-body font-bold text-gray-900">{date}</div>
      <div className="flex-1 h-px bg-gray-200" />
    </div>
  )
}

export default DateDivider
