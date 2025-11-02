import { Loader2 } from 'lucide-react'
import { cn } from '../../utils/cn'

const LoadingSpinner = ({ size = 'default', color = 'primary', className, fullScreen = false }) => {
  const sizes = {
    sm: 'h-4 w-4',
    default: 'h-8 w-8',
    lg: 'h-12 w-12',
    xl: 'h-16 w-16'
  }

  const colors = {
    primary: 'text-primary',
    white: 'text-white',
    gray: 'text-gray-500'
  }

  if (fullScreen) {
    return (
      <div className="fixed inset-0 flex items-center justify-center bg-white bg-opacity-90 z-50">
        <Loader2 className={cn(sizes[size], colors[color], 'animate-spin')} />
      </div>
    )
  }

  return (
    <div className={cn('flex items-center justify-center p-4', className)}>
      <Loader2 className={cn(sizes[size], colors[color], 'animate-spin')} />
    </div>
  )
}

export default LoadingSpinner
