import { Link, useLocation } from 'react-router-dom'
import { Home, FileText, Building2, Settings } from 'lucide-react'

const navigation = [
    { name: 'Dashboard', href: '/', icon: Home },
    { name: 'Applications', href: '/applications', icon: FileText },
    { name: 'Lenders', href: '/lenders', icon: Building2 },
    { name: 'Settings', href: '/settings', icon: Settings },
]

export default function Sidebar() {
    const location = useLocation()

    return (
        <div className="w-64 bg-white border-r border-slate-200 flex flex-col">
            {/* Logo */}
            <div className="h-16 flex items-center px-6 border-b border-slate-200">
                <h1 className="text-xl font-bold text-slate-900">
                    Lender Match
                </h1>
            </div>

            {/* Navigation */}
            <nav className="flex-1 px-4 py-6 space-y-1">
                {navigation.map((item) => {
                    const isActive = location.pathname === item.href ||
                        (item.href !== '/' && location.pathname.startsWith(item.href))

                    return (
                        <Link
                            key={item.name}
                            to={item.href}
                            className={`
                flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors
                ${isActive
                                    ? 'bg-primary-50 text-primary-700'
                                    : 'text-slate-700 hover:bg-slate-50'
                                }
              `}
                        >
                            <item.icon className="w-5 h-5" />
                            {item.name}
                        </Link>
                    )
                })}
            </nav>

            {/* Footer */}
            <div className="p-4 border-t border-slate-200">
                <p className="text-xs text-slate-500 text-center">
                    v1.0.0
                </p>
            </div>
        </div>
    )
}
