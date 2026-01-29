import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { underwritingApi } from '../../services/api'
import { MatchResult, MatchRun } from '../../types'
import { Loader2, CheckCircle2, XCircle, AlertCircle, ChevronRight, Info, ArrowLeft } from 'lucide-react'
import { Button } from '../../components/ui/button'

export default function MatchResults() {
    const { id } = useParams<{ id: string }>()
    const [loading, setLoading] = useState(true)
    const [run, setRun] = useState<MatchRun | null>(null)
    const [results, setResults] = useState<MatchResult[]>([])
    const [error, setError] = useState<string | null>(null)

    const fetchResults = async () => {
        if (!id) return
        setLoading(true)
        setError(null)
        try {
            // 1. Get the latest match run for this application
            const runResponse = await underwritingApi.getLatestRun(parseInt(id))
            const matchRun = runResponse.data
            setRun(matchRun)

            // 2. Get the results for that run if completed
            if (matchRun.status === 'completed') {
                const resultsResponse = await underwritingApi.getResults(matchRun.id)
                // Sort results by fit score descending
                const sortedResults = resultsResponse.data.sort((a: MatchResult, b: MatchResult) => b.fit_score - a.fit_score)
                setResults(sortedResults)
            } else if (matchRun.status === 'failed') {
                setError(matchRun.error_message || 'Underwriting failed.')
            }
        } catch (err: any) {
            console.error('Failed to fetch results:', err)
            if (err.response?.status === 404) {
                setRun(null)
            } else {
                setError(err.response?.data?.detail || 'Failed to load match results.')
            }
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => {
        fetchResults()
    }, [id])

    const startMatching = async () => {
        if (!id) return
        setLoading(true)
        setError(null)
        try {
            await underwritingApi.start(parseInt(id))
            // Poll for results
            fetchResults()
        } catch (err: any) {
            console.error('Failed to start matching:', err)
            setError('Failed to trigger the matching engine. Please verify the application data.')
            setLoading(false)
        }
    }

    if (loading) {
        return (
            <div className="flex flex-col items-center justify-center min-h-[400px]">
                <Loader2 className="w-10 h-10 text-primary-600 animate-spin mb-4" />
                <p className="text-slate-500 animate-pulse">Running matching engine...</p>
            </div>
        )
    }

    if (error || !run) {
        return (
            <div className="max-w-2xl mx-auto text-center py-20">
                <div className="bg-white border border-slate-200 p-8 rounded-2xl shadow-sm">
                    <div className={`w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4 ${error ? 'bg-rose-100' : 'bg-primary-100'}`}>
                        {error ? <AlertCircle className="w-8 h-8 text-rose-600" /> : <Info className="w-8 h-8 text-primary-600" />}
                    </div>
                    <h2 className="text-xl font-bold text-slate-900 mb-2">
                        {error ? 'Underwriting Error' : 'Ready to Match'}
                    </h2>
                    <p className="text-slate-600 mb-8 max-w-md mx-auto">
                        {error || "This application hasn't been evaluated by the matching engine yet. Click below to find the best lenders."}
                    </p>
                    <div className="flex flex-col sm:flex-row gap-4 justify-center">
                        <Button onClick={startMatching} className="bg-primary-600 hover:bg-primary-700 h-11 px-8">
                            {loading ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : null}
                            {error ? 'Retry Matching' : 'Find Best Lenders'}
                        </Button>
                        <Link to="/applications">
                            <Button variant="outline" className="h-11 px-8">Back to Applications</Button>
                        </Link>
                    </div>
                </div>
            </div>
        )
    }

    const eligibleCount = results.filter(r => r.is_eligible).length

    return (
        <div className="max-w-5xl mx-auto pb-20">
            <div className="flex items-center gap-4 mb-8">
                <Link to="/applications" className="p-2 hover:bg-slate-100 rounded-full transition-colors">
                    <ArrowLeft className="w-5 h-5 text-slate-500" />
                </Link>
                <div>
                    <h1 className="text-2xl font-bold text-slate-900">Match Results</h1>
                    <p className="text-slate-500 mt-1">
                        Found <span className="font-semibold text-slate-900">{eligibleCount}</span> eligible matches out of {results.length} lenders evaluated.
                    </p>
                </div>
            </div>

            <div className="grid grid-cols-1 gap-6">
                {results.map((result) => (
                    <div key={result.id} className={`card overflow-hidden border-l-4 ${result.is_eligible ? 'border-l-emerald-500' : 'border-l-slate-300'}`}>
                        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
                            <div className="flex-1">
                                <div className="flex items-center gap-3 mb-2">
                                    <h3 className="text-lg font-bold text-slate-900">{result.lender_name}</h3>
                                    {result.program_name && (
                                        <span className="px-2 py-0.5 bg-slate-100 text-slate-600 rounded text-xs font-medium">
                                            {result.program_name}
                                        </span>
                                    )}
                                    {result.is_eligible ? (
                                        <span className="badge-success flex items-center gap-1">
                                            <CheckCircle2 className="w-3 h-3" /> Eligible
                                        </span>
                                    ) : (
                                        <span className="badge-neutral flex items-center gap-1 text-slate-400">
                                            <XCircle className="w-3 h-3" /> Ineligible
                                        </span>
                                    )}
                                </div>
                                <p className="text-sm text-slate-500 line-clamp-2">
                                    Evaluated against equipment finance policies and credit criteria.
                                </p>
                            </div>

                            <div className="flex items-center gap-8">
                                <div className="text-center">
                                    <div className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-1">Fit Score</div>
                                    <div className={`text-3xl font-black ${result.fit_score >= 80 ? 'text-emerald-500' : result.fit_score >= 50 ? 'text-amber-500' : 'text-slate-400'}`}>
                                        {result.fit_score}%
                                    </div>
                                </div>
                                <Button variant="outline" size="sm" className="hidden md:flex">
                                    View Details <ChevronRight className="w-4 h-4 ml-1" />
                                </Button>
                            </div>
                        </div>

                        {/* Reasoning Section */}
                        <div className="mt-6 pt-6 border-t border-slate-50">
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                <div>
                                    <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-3 flex items-center gap-1">
                                        <CheckCircle2 className="w-3 h-3 text-emerald-500" /> Criteria Met
                                    </h4>
                                    <ul className="space-y-2">
                                        {result.reasons_met.slice(0, 3).map((r, i) => (
                                            <li key={i} className="text-sm text-slate-600 flex items-start gap-2">
                                                <div className="w-1 h-1 rounded-full bg-emerald-400 mt-2" />
                                                {r.message}
                                            </li>
                                        ))}
                                        {result.reasons_met.length > 3 && (
                                            <li className="text-xs text-primary-600 font-medium ml-3 cursor-pointer hover:underline">
                                                + {result.reasons_met.length - 3} more criteria met
                                            </li>
                                        )}
                                    </ul>
                                </div>
                                {result.reasons_failed.length > 0 && (
                                    <div>
                                        <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-3 flex items-center gap-1">
                                            <AlertCircle className="w-3 h-3 text-rose-500" /> Improvement Areas
                                        </h4>
                                        <ul className="space-y-2">
                                            {result.reasons_failed.map((r, i) => (
                                                <li key={i} className="text-sm text-slate-600 flex items-start gap-2">
                                                    <div className="w-1.5 h-1.5 rounded-full bg-rose-400 mt-2 shrink-0" />
                                                    {r.message}
                                                </li>
                                            ))}
                                        </ul>
                                    </div>
                                )}
                            </div>
                        </div>
                    </div>
                ))}

                {results.length === 0 && (
                    <div className="text-center py-12 bg-white rounded-2xl border border-dashed border-slate-200">
                        <Info className="w-12 h-12 text-slate-300 mx-auto mb-4" />
                        <h3 className="text-lg font-medium text-slate-900">No Lenders Found</h3>
                        <p className="text-slate-500">None of our current lenders matched your application criteria.</p>
                    </div>
                )}
            </div>

            <div className="mt-12 text-center">
                <Link to="/applications">
                    <Button variant="ghost">Return to Applications</Button>
                </Link>
            </div>
        </div>
    )
}
