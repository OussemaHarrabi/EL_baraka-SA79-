import { Outlet } from 'react-router-dom'
import BottomNavigation from './BottomNavigation'
import Toast from '../common/Toast'

const MainLayout = () => {
  return (
    <div className="flex flex-col h-full bg-gray-50">
      {/* Main content area with padding for bottom navigation */}
      <main className="flex-1 overflow-y-auto pb-20 md:pb-24">
        <Outlet />
      </main>

      {/* Bottom navigation */}
      <BottomNavigation />

      {/* Toast notifications */}
      <Toast />
    </div>
  )
}

export default MainLayout
