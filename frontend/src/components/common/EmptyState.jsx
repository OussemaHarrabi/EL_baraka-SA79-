import Button from './Button'
import { cn } from '../../utils/cn'

const EmptyState = ({
  icon: Icon,
  title,
  description,
  actionButton,
  className
}) => {
  return (
    <div className={cn('flex flex-col items-center justify-center p-8 text-center', className)}>
      {Icon && (
        <div className="mb-4 rounded-full bg-gray-100 p-6">
          <Icon className="h-12 w-12 text-gray-400" />
        </div>
      )}
      {title && (
        <h3 className="mb-2 text-heading-lg text-gray-900">
          {title}
        </h3>
      )}
      {description && (
        <p className="mb-6 max-w-md text-body text-gray-600">
          {description}
        </p>
      )}
      {actionButton && (
        <Button
          variant={actionButton.variant || 'primary'}
          onClick={actionButton.onClick}
        >
          {actionButton.label}
        </Button>
      )}
    </div>
  )
}

export default EmptyState
