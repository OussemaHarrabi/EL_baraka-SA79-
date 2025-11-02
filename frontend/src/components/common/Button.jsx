import { cn } from '../../utils/cn'
import { Loader2 } from 'lucide-react'

const Button = ({
  children,
  variant = 'primary',
  size = 'default',
  loading = false,
  disabled = false,
  className,
  onClick,
  type = 'button',
  ...props
}) => {
  const baseStyles = 'inline-flex items-center justify-center rounded-lg font-medium transition-all duration-150 focus:outline-none focus:ring-2 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed active:scale-95 min-h-touch'

  const variants = {
    primary: 'bg-primary text-white hover:bg-primary-dark focus:ring-primary shadow-md',
    secondary: 'bg-white text-gray-700 border-2 border-gray-300 hover:bg-gray-50 focus:ring-gray-300',
    danger: 'bg-danger text-white hover:bg-danger-dark focus:ring-danger shadow-md',
    warning: 'bg-warning text-white hover:bg-warning-dark focus:ring-warning shadow-md',
    water: 'bg-water text-white hover:bg-water-dark focus:ring-water shadow-md',
    ghost: 'bg-transparent text-gray-700 hover:bg-gray-100 focus:ring-gray-300'
  }

  const sizes = {
    sm: 'px-4 py-2 text-caption',
    default: 'px-6 py-3 text-body',
    lg: 'px-8 py-4 text-body-xl',
    xl: 'px-10 py-5 text-heading-lg w-full'
  }

  return (
    <button
      type={type}
      className={cn(
        baseStyles,
        variants[variant],
        sizes[size],
        className
      )}
      disabled={disabled || loading}
      onClick={onClick}
      {...props}
    >
      {loading && (
        <Loader2 className="mr-2 h-5 w-5 animate-spin" />
      )}
      {children}
    </button>
  )
}

export default Button
