import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { applicationsApi } from '../../services/api'
import { ApplicationDetail as ApplicationDetailType } from '../../types'
import { Loader2, ArrowLeft, Building2, User2, Wallet2, FileText, ChevronRight } from 'lucide-react'
import { Button } from '../../components/ui/button'

export default function ApplicationDetail() {
    const { id } = useParams<{ id: string }>()
    const [loading, setLoading] = useState(true)
    const [data, setData] = useState<ApplicationDetailType | null>(null)
    const [error, setError] = useState<string | null>(null)

    useEffect(() => {
        const fetchData = async () => {
            if (!id) return
            setLoading(true)
            try {
                const response = await applicationsApi.get(parseInt(id))
                setData(response.data)
            } catch (err: any) {
                console.error('Failed to fetch application details:', err)
                setError('Failed to load application details.')
            } finally {
                setLoading(false)
            }
        }

        fetchData()
    }, [id])

    if (loading) {
        return (
            <div className="flex flex-col items-center justify-center min-h-[400px]">
                <Loader2 className="w-10 h-10 text-primary-600 animate-spin mb-4" />
                <p className="text-slate-500">Loading details...</p>
            </div>
        )
    }

    if (error || !data) {
        return (
            <div className="max-w-2xl mx-auto text-center py-20">
                <div className="bg-rose-50 border border-rose-100 p-8 rounded-2xl">
                    <h2 className="text-xl font-bold text-slate-900 mb-2">Error</h2>
                    <p className="text-slate-600 mb-6">{error || 'Application not found.'}</p>
                    <Link to="/applications">
                        <Button>Back to Applications</Button>
                    </Link>
                </div>
            </div>
        )
    }

    const { business, guarantors, loan_request } = data

    return (
        <div className="max-w-5xl mx-auto pb-20">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
                <div className="flex items-center gap-4">
                    <Link to="/applications" className="p-2 hover:bg-slate-100 rounded-full transition-colors">
                        <ArrowLeft className="w-5 h-5 text-slate-500" />
                    </Link>
                    <div>
                        <h1 className="text-2xl font-bold text-slate-900">{business.name}</h1>
                        <p className="text-slate-500 mt-1">Application ID: #{id} • Submitted {new Date(business.created_at).toLocaleDateString()}</p>
                    </div>
                </div>
                <Link to={`/applications/${id}/results`}>
                    <Button className="bg-primary-600 hover:bg-primary-700">
                        View Match Results <ChevronRight className="w-4 h-4 ml-1" />
                    </Button>
                </Link>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                {/* Business Info */}
                <div className="md:col-span-2 space-y-6">
                    <div className="card">
                        <div className="flex items-center gap-2 mb-6 text-primary-600 font-bold uppercase tracking-wider text-xs">
                            <Building2 className="w-4 h-4" /> Business Information
                        </div>
                        <div className="grid grid-cols-2 gap-y-6">
                            <div>
                                <p className="text-xs text-slate-400 uppercase font-bold tracking-tight mb-1">Entity Name</p>
                                <p className="font-semibold text-slate-900">{business.name}</p>
                            </div>
                            <div>
                                <p className="text-xs text-slate-400 uppercase font-bold tracking-tight mb-1">Industry</p>
                                <p className="font-semibold text-slate-900">{business.industry || 'N/A'}</p>
                            </div>
                            <div>
                                <p className="text-xs text-slate-400 uppercase font-bold tracking-tight mb-1">State</p>
                                <p className="font-semibold text-slate-900">{business.state}</p>
                            </div>
                            <div>
                                <p className="text-xs text-slate-400 uppercase font-bold tracking-tight mb-1">Years in Business</p>
                                <p className="font-semibold text-slate-900">{business.years_in_business} Years</p>
                            </div>
                            <div>
                                <p className="text-xs text-slate-400 uppercase font-bold tracking-tight mb-1">Annual Revenue</p>
                                <p className="font-semibold text-slate-900">${business.annual_revenue.toLocaleString()}</p>
                            </div>
                            <div>
                                <p className="text-xs text-slate-400 uppercase font-bold tracking-tight mb-1">Entity Type</p>
                                <p className="font-semibold text-slate-900">{business.entity_type}</p>
                            </div>
                        </div>
                    </div>

                    <div className="card">
                        <div className="flex items-center gap-2 mb-6 text-primary-600 font-bold uppercase tracking-wider text-xs">
                            <Wallet2 className="w-4 h-4" /> Loan Request Details
                        </div>
                        <div className="grid grid-cols-2 gap-y-6">
                            <div>
                                <p className="text-xs text-slate-400 uppercase font-bold tracking-tight mb-1">Requested Amount</p>
                                <p className="text-xl font-bold text-slate-900">${loan_request.amount.toLocaleString()}</p>
                            </div>
                            <div>
                                <p className="text-xs text-slate-400 uppercase font-bold tracking-tight mb-1">Term</p>
                                <p className="font-semibold text-slate-900">{loan_request.term_months} Months</p>
                            </div>
                            <div>
                                <p className="text-xs text-slate-400 uppercase font-bold tracking-tight mb-1">Equipment Type</p>
                                <p className="font-semibold text-slate-900">{loan_request.equipment_type}</p>
                            </div>
                            <div>
                                <p className="text-xs text-slate-400 uppercase font-bold tracking-tight mb-1">Equipment Cost</p>
                                <p className="font-semibold text-slate-900">${loan_request.equipment_cost?.toLocaleString() || 'N/A'}</p>
                            </div>
                            <div className="col-span-2">
                                <p className="text-xs text-slate-400 uppercase font-bold tracking-tight mb-1">Use Case / Notes</p>
                                <p className="text-sm text-slate-600 bg-slate-50 p-3 rounded-lg border border-slate-100">
                                    {loan_request.use_case || 'No additional notes provided.'}
                                </p>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Guarantors */}
                <div className="space-y-6">
                    <div className="card">
                        <div className="flex items-center gap-2 mb-4 text-primary-600 font-bold uppercase tracking-wider text-xs">
                            <User2 className="w-4 h-4" /> Personal Guarantors
                        </div>
                        <div className="space-y-4">
                            {guarantors.map((g, i) => (
                                <div key={i} className="p-4 rounded-xl border border-slate-100 bg-slate-50">
                                    <p className="font-bold text-slate-900 mb-1">{g.name}</p>
                                    <div className="grid grid-cols-2 gap-2 text-xs text-slate-500">
                                        <div>
                                            <span className="font-semibold text-slate-700">FICO Score:</span> {g.fico_score || 'N/A'}
                                        </div>
                                        <div>
                                            <span className="font-semibold text-slate-700">Ownership:</span> {g.ownership_percentage}%
                                        </div>
                                        <div className="col-span-2">
                                            <span className="font-semibold text-slate-700">BK History:</span> {g.bankruptcy_flag ? 'Yes' : 'No'}
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>

                    <div className="card bg-slate-900 text-white border-0 shadow-lg shadow-slate-200">
                        <div className="flex items-center gap-2 mb-4 font-bold uppercase tracking-wider text-xs text-white/60">
                            <FileText className="w-4 h-4" /> Underwriting Status
                        </div>
                        <p className="text-2xl font-bold mb-1">Ready to Fund</p>
                        <p className="text-white/60 text-xs mb-6">Based on latest match run. Check results for details.</p>
                        <Link to={`/applications/${id}/results`}>
                            <Button className="w-full bg-white text-slate-900 hover:bg-slate-100">
                                View Results
                            </Button>
                        </Link>
                    </div>
                </div>
            </div>
        </div>
    )
}
