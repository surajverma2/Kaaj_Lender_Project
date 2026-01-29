import { Link } from 'react-router-dom'
import { Building2 } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { lendersApi } from '@/services/api'
import { Lender } from '@/types'

export default function LendersList() {
    const { data: lenders, isLoading } = useQuery({
        queryKey: ['lenders'],
        queryFn: async () => {
            const response = await lendersApi.list()
            return response.data as Lender[]
        },
    })

    return (
        <div className="space-y-6">
            <div>
                <h1 className="text-2xl font-bold text-slate-900">Lenders</h1>
                <p className="text-slate-600 mt-1">Browse lender policies and programs</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {isLoading ? (
                    <div className="col-span-3 text-center py-12">
                        <p className="text-slate-600">Loading lenders...</p>
                    </div>
                ) : !lenders || lenders.length === 0 ? (
                    <div className="col-span-3 card text-center py-12">
                        <Building2 className="w-12 h-12 text-slate-300 mx-auto mb-3" />
                        <p className="text-slate-600">No lenders found</p>
                    </div>
                ) : (
                    lenders.map((lender) => (
                        <Link
                            key={lender.id}
                            to={`/lenders/${lender.id}`}
                            className="card hover:shadow-md transition-shadow"
                        >
                            <div className="flex items-start gap-4">
                                <div className="w-12 h-12 bg-primary-100 rounded-xl flex items-center justify-center flex-shrink-0">
                                    <Building2 className="w-6 h-6 text-primary-600" />
                                </div>
                                <div className="flex-1 min-w-0">
                                    <h3 className="font-semibold text-slate-900 truncate">{lender.name}</h3>
                                    <p className="text-sm text-slate-600 mt-1 line-clamp-2">
                                        {lender.description || 'No description'}
                                    </p>
                                    <div className="flex items-center gap-2 mt-3">
                                        <span className={lender.is_active ? 'badge-success' : 'badge-neutral'}>
                                            {lender.is_active ? 'Active' : 'Inactive'}
                                        </span>
                                    </div>
                                </div>
                            </div>
                        </Link>
                    ))
                )}
            </div>
        </div>
    )
}
