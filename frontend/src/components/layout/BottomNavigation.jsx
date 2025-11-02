import { Home, BarChart3, Brain, Settings, ScrollText } from 'lucide-react'
import { useNavigate, useLocation } from 'react-router-dom'
import { cn } from '../../utils/cn'
import { ROUTES } from '../../utils/constants'

const BottomNavigation = () => {
  const navigate = useNavigate()
  const location = useLocation()

  const navItems = [
    {
      icon: Home,
      label: 'Home',
      path: ROUTES.DASHBOARD,
      ariaLabel: 'Go to dashboard'
    },
    {
      icon: BarChart3,
      label: 'Monitor',
      path: ROUTES.MONITOR,
      ariaLabel: 'Go to field monitor'
    },
    {
      icon: Brain,
      label: 'Schedule',
      path: ROUTES.SCHEDULE,
      ariaLabel: 'Go to smart schedule'
    },
    {
      icon: Settings,
      label: 'Settings',
      path: ROUTES.SETTINGS,
      ariaLabel: 'Go to settings'
    },
    {
      icon: ScrollText,
      label: 'Activity',
      path: ROUTES.ACTIVITY,
      ariaLabel: 'Go to activity log'
    }
  ]

  return (
    <nav
      className="fixed bottom-0 left-0 right-0 z-40 bg-white border-t border-gray-200 shadow-lg safe-area-bottom"
      role="navigation"
      aria-label="Main navigation"
    >
      <div className="flex items-center justify-around h-16 md:h-18 max-w-screen-xl mx-auto">
        {navItems.map((item) => {
          const Icon = item.icon
          const isActive = location.pathname === item.path

          return (
            <button
              key={item.path}
              onClick={() => navigate(item.path)}
              className={cn(
                'flex flex-col items-center justify-center gap-1 min-h-touch min-w-touch flex-1 transition-colors',
                isActive
                  ? 'text-primary'
                  : 'text-gray-500 hover:text-gray-700'
              )}
              aria-label={item.ariaLabel}
              aria-current={isActive ? 'page' : undefined}
            >
              <Icon className={cn('h-6 w-6', isActive && 'stroke-[2.5]')} />
              <span
                className={cn(
                  'text-xs font-medium',
                  isActive ? 'block' : 'hidden md:block'
                )}
              >
                {item.label}
              </span>
            </button>
          )
        })}
      </div>
    </nav>
  )
}

export default BottomNavigation
