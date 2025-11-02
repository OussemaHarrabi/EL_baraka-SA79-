import { ArrowLeft } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { cn } from '../../utils/cn'

const PageHeader = ({
  title,
  subtitle,
  backButton = false,
  actionButton,
  className
}) => {
  const navigate = useNavigate()

  return (
    <header
      className={cn(
        'sticky top-0 z-40 bg-white border-b border-gray-200 safe-area-top',
        className
      )}
    >
      <div className="flex items-center justify-between px-4 py-4 md:px-6">
        <div className="flex items-center gap-3 flex-1">
          {backButton && (
            <button
              onClick={() => navigate(-1)}
              className="flex items-center justify-center min-h-touch min-w-touch rounded-full hover:bg-gray-100 transition-colors"
              aria-label="Go back"
            >
              <ArrowLeft className="h-6 w-6 text-gray-700" />
            </button>
          )}
          <div className="flex-1">
            <h1 className="text-heading-lg text-gray-900">{title}</h1>
            {subtitle && (
              <p className="text-caption text-gray-600 mt-1">{subtitle}</p>
            )}
          </div>
        </div>
        {actionButton && (
          <div className="ml-3">
            {actionButton}
          </div>
        )}
      </div>
    </header>
  )
}

export default PageHeader
