import { Link } from 'react-router-dom'
import { FileText, Building2, TrendingUp, Plus, Loader2, ArrowRight, ShieldCheck } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { applicationsApi, lendersApi } from '../../services/api'
import { LoanRequest, Lender } from '../../types'
import { Button } from '../../components/ui/button'

export default function Dashboard() {
    // 1. Fetch Applications
    const { data: applications, isLoading: loadingApps } = useQuery({
        queryKey: ['applications'],
        queryFn: async () => {
            const response = await applicationsApi.list({ limit: 5 })
            return response.data as LoanRequest[]
        }
    })

    // 2. Fetch Lenders
    const { data: lenders, isLoading: loadingLenders } = useQuery({
        queryKey: ['lenders'],
        queryFn: async () => {
            const response = await lendersApi.list()
            return response.data as Lender[]
        }
    })

    const isLoading = loadingApps || loadingLenders
    const totalApps = applications?.length || 0
    const activeLenders = lenders?.filter(l => l.is_active) || []

    // Recent applications (first 5)
    const recentApps = applications?.slice(0, 5) || []

    if (isLoading) {
        return (
            <div className="flex flex-col items-center justify-center min-h-[400px]">
                <Loader2 className="w-10 h-10 text-primary-600 animate-spin mb-4" />
                <p className="text-slate-500">Loading your dashboard...</p>
            </div>
        )
    }

    return (
        <div className="space-y-8 max-w-7xl mx-auto">
            {/* Welcome section */}
            <div>
                <h1 className="text-2xl font-bold text-slate-900">Dashboard</h1>
                <p className="text-slate-600 mt-1">
                    Manage your loan applications and lender matching criteria.
                </p>
            </div>

            {/* Stats cards */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div className="card hover:shadow-md transition-shadow">
                    <div className="flex items-center justify-between">
                        <div>
                            <p className="text-sm font-medium text-slate-500">Total Applications</p>
                            <p className="text-3xl font-black text-slate-900 mt-2">{totalApps}</p>
                        </div>
                        <div className="w-12 h-12 bg-primary-100 rounded-xl flex items-center justify-center">
                            <FileText className="w-6 h-6 text-primary-600" />
                        </div>
                    </div>
                </div>

                <div className="card hover:shadow-md transition-shadow">
                    <div className="flex items-center justify-between">
                        <div>
                            <p className="text-sm font-medium text-slate-500">Active Lenders</p>
                            <p className="text-3xl font-black text-slate-900 mt-2">{activeLenders.length}</p>
                        </div>
                        <div className="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center">
                            <Building2 className="w-6 h-6 text-blue-600" />
                        </div>
                    </div>
                    <div className="mt-4 flex flex-wrap gap-1">
                        {activeLenders.slice(0, 3).map(l => (
                            <span key={l.id} className="text-[10px] px-1.5 py-0.5 bg-slate-100 text-slate-600 rounded">
                                {l.name}
                            </span>
                        ))}
                    </div>
                </div>

                <div className="card hover:shadow-md transition-shadow">
                    <div className="flex items-center justify-between">
                        <div>
                            <p className="text-sm font-medium text-slate-500">Avg App Amount</p>
                            <p className="text-3xl font-black text-slate-900 mt-2">
                                {totalApps > 0
                                    ? `$${Math.round(applications!.reduce((sum, app) => sum + app.amount, 0) / totalApps).toLocaleString()}`
                                    : '--'
                                }
                            </p>
                        </div>
                        <div className="w-12 h-12 bg-emerald-100 rounded-xl flex items-center justify-center">
                            <TrendingUp className="w-6 h-6 text-emerald-600" />
                        </div>
                    </div>
                    <p className="text-sm text-slate-500 mt-4">
                        Based on {totalApps} total applications
                    </p>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Recent Applications Table */}
                <div className="lg:col-span-2 space-y-4">
                    <div className="flex items-center justify-between">
                        <h2 className="text-lg font-bold text-slate-900">Recent Applications</h2>
                        <Link to="/applications" className="text-sm font-semibold text-primary-600 hover:text-primary-700 flex items-center gap-1">
                            View all <ArrowRight className="w-4 h-4" />
                        </Link>
                    </div>

                    <div className="card p-0 overflow-hidden">
                        {recentApps.length > 0 ? (
                            <div className="overflow-x-auto">
                                <table className="w-full text-left">
                                    <thead className="bg-slate-50 border-b border-slate-100">
                                        <tr>
                                            <th className="px-6 py-3 text-xs font-bold text-slate-500 uppercase">Application</th>
                                            <th className="px-6 py-3 text-xs font-bold text-slate-500 uppercase text-right">Amount</th>
                                            <th className="px-6 py-3 text-xs font-bold text-slate-500 uppercase">Status</th>
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-slate-50 text-sm">
                                        {recentApps.map((app) => (
                                            <tr key={app.id} className="hover:bg-slate-50/50 transition-colors cursor-pointer group" onClick={() => window.location.href = `/applications/${app.id}`}>
                                                <td className="px-6 py-4">
                                                    <div className="font-semibold text-slate-900 group-hover:text-primary-600 transition-colors">#{app.id}</div>
                                                    <div className="text-xs text-slate-500">{app.equipment_type} - {new Date(app.created_at).toLocaleDateString()}</div>
                                                </td>
                                                <td className="px-6 py-4 text-right font-medium text-slate-700">
                                                    ${app.amount.toLocaleString()}
                                                </td>
                                                <td className="px-6 py-4">
                                                    <span className={`px-2 py-0.5 rounded text-[10px] font-black uppercase ${app.status === 'matched' ? 'bg-emerald-100 text-emerald-800' :
                                                        app.status === 'draft' ? 'bg-amber-100 text-amber-800' : 'bg-slate-100 text-slate-600'
                                                        }`}>
                                                        {app.status}
                                                    </span>
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        ) : (
                            <div className="text-center py-16">
                                <FileText className="w-12 h-12 text-slate-200 mx-auto mb-4" />
                                <p className="text-slate-500 mb-6">No applications found in your database.</p>
                                <Link to="/applications/new">
                                    <Button className="bg-primary-600 hover:bg-primary-700">
                                        <Plus className="w-4 h-4 mr-2" /> Create First Application
                                    </Button>
                                </Link>
                            </div>
                        )}
                    </div>
                </div>

                {/* Quick Actions & Tips */}
                <div className="space-y-6">
                    <div className="card">
                        <h3 className="text-lg font-bold text-slate-900 mb-4">Quick Actions</h3>
                        <div className="space-y-3">
                            <Link to="/applications/new" className="flex items-center justify-between p-3 rounded-xl border border-slate-100 hover:border-primary-200 hover:bg-primary-50 transition-all group">
                                <div className="flex items-center gap-3">
                                    <div className="w-8 h-8 rounded-lg bg-primary-100 flex items-center justify-center">
                                        <Plus className="w-4 h-4 text-primary-600" />
                                    </div>
                                    <span className="text-sm font-semibold text-slate-700">New Application</span>
                                </div>
                                <ArrowRight className="w-4 h-4 text-slate-300 group-hover:text-primary-400 group-hover:translate-x-1 transition-all" />
                            </Link>

                            <Link to="/lenders" className="flex items-center justify-between p-3 rounded-xl border border-slate-100 hover:border-blue-200 hover:bg-blue-50 transition-all group">
                                <div className="flex items-center gap-3">
                                    <div className="w-8 h-8 rounded-lg bg-blue-100 flex items-center justify-center">
                                        <Building2 className="w-4 h-4 text-blue-600" />
                                    </div>
                                    <span className="text-sm font-semibold text-slate-700">Manage Lenders</span>
                                </div>
                                <ArrowRight className="w-4 h-4 text-slate-300 group-hover:text-blue-400 group-hover:translate-x-1 transition-all" />
                            </Link>
                        </div>
                    </div>

                    <div className="relative group overflow-hidden bg-slate-900 rounded-3xl p-7 text-white shadow-xl shadow-slate-200 border-0">
                        {/* Abstract background accent */}
                        <div className="absolute top-0 right-0 w-32 h-32 bg-primary-500/10 rounded-full blur-[40px] -mr-16 -mt-16 pointer-events-none" />

                        <div className="relative z-10">
                            <div className="flex items-center gap-4 mb-6">
                                <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-primary-500 to-indigo-600 flex items-center justify-center shadow-lg shadow-primary-500/20 ring-4 ring-slate-900/50">
                                    <ShieldCheck className="w-6 h-6 text-white" />
                                </div>
                                <div>
                                    <h3 className="text-lg font-bold tracking-tight">Policy Engine</h3>
                                    <div className="flex items-center gap-1.5 mt-0.5">
                                        <div className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
                                        <span className="text-[10px] font-black uppercase tracking-widest text-slate-400">Live Engine</span>
                                    </div>
                                </div>
                            </div>

                            <p className="text-slate-400 text-sm leading-relaxed mb-6">
                                Automated underwriting evaluating <span className="text-white font-semibold">19+ unique criteria</span> across our partner network.
                            </p>

                            <div className="grid grid-cols-2 gap-2 mb-6 text-center">
                                <div className="p-3 rounded-2xl bg-white/5 border border-white/5">
                                    <p className="text-[10px] font-bold text-slate-500 uppercase tracking-tight mb-1">Pass Ratio</p>
                                    <p className="text-lg font-black text-emerald-400">92%</p>
                                </div>
                                <div className="p-3 rounded-2xl bg-white/5 border border-white/5">
                                    <p className="text-[10px] font-bold text-slate-500 uppercase tracking-tight mb-1">Latency</p>
                                    <p className="text-lg font-black text-primary-400">380ms</p>
                                </div>
                            </div>

                            <div className="pt-5 border-t border-slate-800/50 flex items-center justify-between group/action cursor-pointer">
                                <span className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-500 group-hover/action:text-primary-400 transition-colors">Risk Assessment Ready</span>
                                <ArrowRight className="w-4 h-4 text-slate-700 group-hover/action:text-primary-400 group-hover/action:translate-x-1 transition-all" />
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    )
}
