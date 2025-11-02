import { cn } from '../../utils/cn'

const Card = ({
  children,
  padding = 'default',
  shadow = 'default',
  onClick,
  className,
  ...props
}) => {
  const baseStyles = 'bg-white rounded-xl transition-all duration-150'

  const paddings = {
    none: 'p-0',
    sm: 'p-3',
    default: 'p-4',
    lg: 'p-6',
    xl: 'p-8'
  }

  const shadows = {
    none: '',
    sm: 'shadow-sm',
    default: 'shadow-md',
    lg: 'shadow-lg',
    xl: 'shadow-xl'
  }

  const interactiveStyles = onClick ? 'cursor-pointer hover:shadow-lg active:scale-[0.99]' : ''

  return (
    <div
      className={cn(
        baseStyles,
        paddings[padding],
        shadows[shadow],
        interactiveStyles,
        className
      )}
      onClick={onClick}
      role={onClick ? 'button' : undefined}
      tabIndex={onClick ? 0 : undefined}
      onKeyDown={onClick ? (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault()
          onClick(e)
        }
      } : undefined}
      {...props}
    >
      {children}
    </div>
  )
}

export default Card
