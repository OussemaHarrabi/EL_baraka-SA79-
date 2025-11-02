import { useEffect } from 'react'
import { X, CheckCircle, AlertCircle, Info } from 'lucide-react'
import { cn } from '../../utils/cn'
import useStore from '../../store/useStore'

const Toast = () => {
  const { ui, hideToast } = useStore()
  const toast = ui.toast

  useEffect(() => {
    if (toast) {
      const timer = setTimeout(() => {
        hideToast()
      }, 5000)
      return () => clearTimeout(timer)
    }
  }, [toast, hideToast])

  if (!toast) return null

  const icons = {
    success: CheckCircle,
    error: AlertCircle,
    info: Info
  }

  const colors = {
    success: 'bg-primary text-white',
    error: 'bg-danger text-white',
    info: 'bg-water text-white'
  }

  const Icon = icons[toast.type] || Info

  return (
    <div className="fixed top-4 left-1/2 -translate-x-1/2 z-50 animate-slide-down md:top-auto md:bottom-4 md:left-auto md:right-4 md:translate-x-0">
      <div
        className={cn(
          'flex items-center gap-3 rounded-lg px-4 py-3 shadow-lg min-w-[300px] max-w-[90vw] md:max-w-md',
          colors[toast.type]
        )}
      >
        <Icon className="h-5 w-5 flex-shrink-0" />
        <p className="flex-1 text-body">{toast.message}</p>
        <button
          onClick={hideToast}
          className="flex-shrink-0 rounded-full p-1 hover:bg-white/20 transition-colors"
          aria-label="Close notification"
        >
          <X className="h-4 w-4" />
        </button>
      </div>
    </div>
  )
}

export default Toast
