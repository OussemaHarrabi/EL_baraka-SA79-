const SettingSection = ({ title, children }) => {
  return (
    <div className="mb-6">
      <h3 className="text-body-xl font-bold text-gray-900 mb-4 px-4 md:px-0">
        {title}
      </h3>
      <div className="space-y-3">
        {children}
      </div>
      <div className="mt-6 border-b border-gray-200" />
    </div>
  )
}

export default SettingSection
