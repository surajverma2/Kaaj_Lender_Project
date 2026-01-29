import { useLocation } from 'react-router-dom'
import { Bell, User } from 'lucide-react'

export default function Header() {
    const location = useLocation()

    // Get page title from route
    const getPageTitle = () => {
        const path = location.pathname
        if (path === '/') return 'Dashboard'
        if (path.startsWith('/applications')) return 'Applications'
        if (path.startsWith('/lenders')) return 'Lenders'
        if (path.startsWith('/settings')) return 'Settings'
        return 'Lender Matching Platform'
    }

    return (
        <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-6">
            <div>
                <h2 className="text-lg font-semibold text-slate-900">
                    {getPageTitle()}
                </h2>
            </div>

            <div className="flex items-center gap-4">
                {/* Notifications */}
                <button className="p-2 rounded-lg hover:bg-slate-100 transition-colors">
                    <Bell className="w-5 h-5 text-slate-600" />
                </button>

                {/* User menu */}
                <button className="flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-slate-100 transition-colors">
                    <div className="w-8 h-8 rounded-full bg-primary-100 flex items-center justify-center">
                        <User className="w-4 h-4 text-primary-700" />
                    </div>
                    <span className="text-sm font-medium text-slate-700">Admin</span>
                </button>
            </div>
        </header>
    )
}
