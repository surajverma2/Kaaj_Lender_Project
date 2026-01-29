import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { Plus, Search, Loader2, ChevronRight } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { applicationsApi } from '@/services/api'
import { LoanRequest } from '@/types'
import { Button } from '@/components/ui/button'

export default function ApplicationsList() {
    const [searchTerm, setSearchTerm] = useState('')
    const [statusFilter, setStatusFilter] = useState('')
    const [debouncedSearch, setDebouncedSearch] = useState('')

    // Debounce search term
    useEffect(() => {
        const timer = setTimeout(() => {
            setDebouncedSearch(searchTerm)
        }, 300)
        return () => clearTimeout(timer)
    }, [searchTerm])

    const { data: applications, isLoading } = useQuery({
        queryKey: ['applications', statusFilter, debouncedSearch],
        queryFn: async () => {
            const response = await applicationsApi.list({
                status_filter: statusFilter || undefined,
                search: debouncedSearch || undefined
            })
            return response.data as LoanRequest[]
        },
    })

    return (
        <div className="space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-slate-900">Applications</h1>
                    <p className="text-slate-600 mt-1">Manage loan applications</p>
                </div>

                <Link to="/applications/new" className="btn-primary flex items-center gap-2">
                    <Plus className="w-4 h-4" />
                    New Application
                </Link>
            </div>

            {/* Search and filters */}
            <div className="card shadow-sm border-slate-100">
                <div className="flex flex-col md:flex-row items-center gap-4">
                    <div className="flex-1 w-full relative">
                        <Search className="w-5 h-5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                        <input
                            type="text"
                            placeholder="Search by company or equipment..."
                            className="input pl-10 h-11"
                            value={searchTerm}
                            onChange={(e) => setSearchTerm(e.target.value)}
                        />
                    </div>

                    <select
                        className="input w-full md:w-48 h-11"
                        value={statusFilter}
                        onChange={(e) => setStatusFilter(e.target.value)}
                    >
                        <option value="">All Statuses</option>
                        <option value="draft">Draft</option>
                        <option value="submitted">Submitted</option>
                        <option value="matched">Matched</option>
                        <option value="rejected">Rejected</option>
                    </select>
                </div>
            </div>

            {/* Applications table */}
            <div className="card shadow-sm border-slate-100 p-0 overflow-hidden">
                {isLoading ? (
                    <div className="flex flex-col items-center justify-center py-20">
                        <Loader2 className="w-10 h-10 text-primary-600 animate-spin mb-4" />
                        <p className="text-slate-500">Filtering applications...</p>
                    </div>
                ) : !applications || applications.length === 0 ? (
                    <div className="text-center py-20 bg-slate-50/50">
                        <div className="bg-white w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4 shadow-sm border border-slate-100">
                            <Search className="w-8 h-8 text-slate-300" />
                        </div>
                        <h3 className="text-lg font-bold text-slate-900 mb-1">No applications found</h3>
                        <p className="text-slate-500 mb-8 max-w-sm mx-auto">
                            {searchTerm || statusFilter
                                ? "We couldn't find any applications matching your current filters."
                                : "You haven't created any loan applications yet."}
                        </p>
                        {!(searchTerm || statusFilter) && (
                            <Link to="/applications/new" className="btn-primary inline-flex items-center gap-2">
                                <Plus className="w-4 h-4" />
                                Create First Application
                            </Link>
                        )}
                        {(searchTerm || statusFilter) && (
                            <Button variant="outline" onClick={() => { setSearchTerm(''); setStatusFilter(''); }}>
                                Clear All Filters
                            </Button>
                        )}
                    </div>
                ) : (
                    <div className="overflow-x-auto">
                        <table className="w-full">
                            <thead>
                                <tr className="bg-slate-50 border-b border-slate-200">
                                    <th className="text-left py-4 px-6 text-xs font-bold text-slate-500 uppercase tracking-wider">ID</th>
                                    <th className="text-left py-4 px-6 text-xs font-bold text-slate-500 uppercase tracking-wider">Amount</th>
                                    <th className="text-left py-4 px-6 text-xs font-bold text-slate-500 uppercase tracking-wider">Equipment</th>
                                    <th className="text-left py-4 px-6 text-xs font-bold text-slate-500 uppercase tracking-wider">Term</th>
                                    <th className="text-left py-4 px-6 text-xs font-bold text-slate-500 uppercase tracking-wider">Status</th>
                                    <th className="text-left py-4 px-6 text-xs font-bold text-slate-500 uppercase tracking-wider">Created</th>
                                    <th className="text-right py-4 px-6 text-xs font-bold text-slate-500 uppercase tracking-wider">Actions</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-100">
                                {applications.map((app) => (
                                    <tr key={app.id} className="hover:bg-slate-50/80 transition-colors group">
                                        <td className="py-4 px-6 text-sm font-semibold text-slate-900 group-hover:text-primary-600">#{app.id}</td>
                                        <td className="py-4 px-6 text-sm font-bold text-slate-900">
                                            ${app.amount.toLocaleString()}
                                        </td>
                                        <td className="py-4 px-6 text-sm text-slate-600 font-medium">{app.equipment_type}</td>
                                        <td className="py-4 px-6 text-sm text-slate-500">{app.term_months} months</td>
                                        <td className="py-4 px-6">
                                            <span className={`px-2 py-0.5 rounded text-[10px] font-black uppercase ${app.status === 'matched' ? 'bg-emerald-100 text-emerald-800' :
                                                app.status === 'draft' ? 'bg-amber-100 text-amber-800' :
                                                    app.status === 'submitted' ? 'bg-blue-100 text-blue-800' :
                                                        'bg-slate-100 text-slate-600'
                                                }`}>
                                                {app.status}
                                            </span>
                                        </td>
                                        <td className="py-4 px-6 text-sm text-slate-500 font-medium">
                                            {new Date(app.created_at).toLocaleDateString()}
                                        </td>
                                        <td className="py-4 px-6 text-right">
                                            <Link
                                                to={`/applications/${app.id}`}
                                                className="inline-flex items-center text-sm font-bold text-primary-600 hover:text-primary-700 hover:underline"
                                            >
                                                View <ChevronRight className="w-4 h-4 ml-0.5" />
                                            </Link>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                )}
            </div>
        </div>
    )
}
