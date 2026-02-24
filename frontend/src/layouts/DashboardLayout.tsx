import { Outlet, Link, useLocation } from 'react-router-dom'
import { 
  LayoutDashboard, 
  Activity, 
  Handshake, 
  FileText, 
  Settings,
  Shield
} from 'lucide-react'
import clsx from 'clsx'

export default function DashboardLayout() {
  const location = useLocation()
  
  const navItems = [
    { path: '/dashboard/overview', icon: LayoutDashboard, label: 'Overview' },
    { path: '/dashboard/live', icon: Activity, label: 'Live Monitor' },
    { path: '/dashboard/handoffs', icon: Handshake, label: 'Handoffs' },
    { path: '/dashboard/rules', icon: Settings, label: 'Rules' },
  ]
  
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Sidebar */}
      <aside className="fixed left-0 top-0 h-full w-64 bg-white border-r border-gray-200 z-40 hidden lg:block">
        <div className="flex items-center space-x-2 p-6 border-b border-gray-200">
          <Shield className="w-6 h-6 text-primary-600" />
          <span className="text-lg font-bold text-gray-900">Agent Handoff</span>
        </div>
        
        <nav className="p-4 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon
            const isActive = location.pathname === item.path
            return (
              <Link
                key={item.path}
                to={item.path}
                className={clsx(
                  'flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors touch-target',
                  isActive
                    ? 'bg-primary-50 text-primary-700 font-medium'
                    : 'text-gray-700 hover:bg-gray-100'
                )}
              >
                <Icon className="w-5 h-5" />
                <span>{item.label}</span>
              </Link>
            )
          })}
        </nav>
      </aside>
      
      {/* Mobile Navigation */}
      <div className="lg:hidden fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 z-40">
        <nav className="flex justify-around p-2">
          {navItems.map((item) => {
            const Icon = item.icon
            const isActive = location.pathname === item.path
            return (
              <Link
                key={item.path}
                to={item.path}
                className={clsx(
                  'flex flex-col items-center space-y-1 px-4 py-2 rounded-lg transition-colors touch-target',
                  isActive
                    ? 'text-primary-700'
                    : 'text-gray-600'
                )}
              >
                <Icon className="w-5 h-5" />
                <span className="text-xs">{item.label}</span>
              </Link>
            )
          })}
        </nav>
      </div>
      
      {/* Main Content */}
      <main className="lg:ml-64 pb-16 lg:pb-0">
        <div className="p-4 sm:p-6 lg:p-8">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
