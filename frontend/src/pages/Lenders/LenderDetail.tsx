import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { lendersApi } from '../../services/api'
import { Lender, LenderProgram, PolicyRule } from '../../types'
import {
    Loader2,
    ArrowLeft,
    Phone,
    ChevronRight,
    ShieldCheck,
    AlertTriangle,
    Info,
    Layers,
    Plus,
    Edit2,
    Trash2
} from 'lucide-react'
import { Button } from '../../components/ui/button'
import { ProgramModal } from './components/ProgramModal'
import { RuleModal } from './components/RuleModal'

interface ProgramWithRules extends LenderProgram {
    rules?: PolicyRule[]
}

interface LenderWithPrograms extends Lender {
    programs: ProgramWithRules[]
}

export default function LenderDetail() {
    const { id } = useParams<{ id: string }>()
    const [loading, setLoading] = useState(true)
    const [lender, setLender] = useState<LenderWithPrograms | null>(null)
    const [error, setError] = useState<string | null>(null)
    const [expandedProgram, setExpandedProgram] = useState<number | null>(null)

    // Modal states
    const [programModalOpen, setProgramModalOpen] = useState(false)
    const [activeProgram, setActiveProgram] = useState<LenderProgram | null>(null)

    const [ruleModalOpen, setRuleModalOpen] = useState(false)
    const [activeRule, setActiveRule] = useState<PolicyRule | null>(null)
    const [targetProgramId, setTargetProgramId] = useState<number | null>(null)

    const fetchLender = async () => {
        if (!id) return
        try {
            // 1. Get lender with programs
            const response = await lendersApi.get(parseInt(id))
            const lenderData = response.data as LenderWithPrograms

            // 2. For each program, fetch its rules
            const programsWithRules = await Promise.all(
                lenderData.programs.map(async (p) => {
                    try {
                        const rulesResponse = await lendersApi.getProgram(p.id)
                        return { ...p, rules: rulesResponse.data.rules }
                    } catch (e) {
                        console.error(`Failed to fetch rules for program ${p.id}`, e)
                        return p
                    }
                })
            )

            setLender({ ...lenderData, programs: programsWithRules })
            if (programsWithRules.length > 0 && expandedProgram === null) {
                setExpandedProgram(programsWithRules[0].id)
            }
        } catch (err: any) {
            console.error('Failed to fetch lender details:', err)
            setError('Failed to load lender details.')
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => {
        fetchLender()
    }, [id])

    const handleDeleteProgram = async (programId: number) => {
        if (!confirm('Are you sure you want to delete this program and all its rules?')) return
        try {
            await lendersApi.deleteProgram(programId)
            fetchLender()
        } catch (err) {
            alert('Failed to delete program.')
        }
    }

    const handleDeleteRule = async (ruleId: number) => {
        if (!confirm('Are you sure you want to delete this rule?')) return
        try {
            await lendersApi.deleteRule(ruleId)
            fetchLender()
        } catch (err) {
            alert('Failed to delete rule.')
        }
    }

    if (loading) {
        return (
            <div className="flex flex-col items-center justify-center min-h-[400px]">
                <Loader2 className="w-10 h-10 text-primary-600 animate-spin mb-4" />
                <p className="text-slate-500">Loading lender profile...</p>
            </div>
        )
    }

    if (error || !lender) {
        return (
            <div className="max-w-2xl mx-auto text-center py-20">
                <div className="bg-rose-50 border border-rose-100 p-8 rounded-2xl">
                    <h2 className="text-xl font-bold text-slate-900 mb-2">Error</h2>
                    <p className="text-slate-600 mb-6">{error || 'Lender not found.'}</p>
                    <Link to="/lenders">
                        <Button>Back to Lenders</Button>
                    </Link>
                </div>
            </div>
        )
    }

    return (
        <div className="max-w-6xl mx-auto pb-20 px-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
                <div className="flex items-center gap-4">
                    <Link to="/lenders" className="p-2 hover:bg-slate-100 rounded-full transition-colors">
                        <ArrowLeft className="w-5 h-5 text-slate-500" />
                    </Link>
                    <div>
                        <h1 className="text-2xl font-bold text-slate-900">{lender.name}</h1>
                        <div className="flex items-center gap-3 mt-1 text-sm text-slate-500">
                            <span className={`inline-flex items-center gap-1 ${lender.is_active ? 'text-emerald-600' : 'text-slate-400'}`}>
                                <div className={`w-1.5 h-1.5 rounded-full ${lender.is_active ? 'bg-emerald-500' : 'bg-slate-300'}`} />
                                {lender.is_active ? 'Active Partner' : 'Inactive'}
                            </span>
                            <span>•</span>
                            <span>Created {new Date(lender.created_at).toLocaleDateString()}</span>
                        </div>
                    </div>
                </div>

                <Button onClick={() => { setActiveProgram(null); setProgramModalOpen(true); }} className="btn-primary">
                    <Plus className="w-4 h-4 mr-2" /> Add Program
                </Button>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Sidebar Info */}
                <div className="space-y-6">
                    <div className="card shadow-sm">
                        <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-4">Lender Overview</h3>
                        <p className="text-sm text-slate-600 mb-6 leading-relaxed">
                            {lender.description || "No description available for this lender."}
                        </p>

                        <div className="space-y-4 pt-6 border-t border-slate-50">
                            <div>
                                <h4 className="text-xs font-bold text-slate-400 uppercase tracking-tight mb-2 flex items-center gap-1">
                                    <Phone className="w-3 h-3" /> Contact Info
                                </h4>
                                <p className="text-sm text-slate-800 whitespace-pre-line">
                                    {lender.contact_info || "No contact info available."}
                                </p>
                            </div>
                        </div>
                    </div>

                    <div className="card bg-slate-900 text-white border-0 shadow-lg p-7">
                        <Layers className="w-8 h-8 opacity-40 mb-4" />
                        <h3 className="text-lg font-bold mb-1">Programs Overview</h3>
                        <p className="text-slate-400 text-sm mb-4 leading-relaxed">
                            Currently offering {lender.programs.length} active credit programs across {Math.max(0, ...lender.programs.map(p => p.tier_level))} tiers.
                        </p>
                    </div>
                </div>

                {/* Main Content - Programs & Rules */}
                <div className="lg:col-span-2 space-y-6">
                    <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2 mb-4">
                        Credit Programs & Underwriting Rules
                    </h2>

                    {lender.programs.map((program) => (
                        <div key={program.id} className={`card overflow-hidden transition-all duration-300 p-0 ${expandedProgram === program.id ? 'ring-2 ring-primary-500 border-transparent shadow-lg' : 'hover:border-slate-300 shadow-sm'}`}>
                            {/* Program Header */}
                            <div className="p-5">
                                <div className="flex items-start justify-between gap-4">
                                    <div
                                        className="flex-1 min-w-0 cursor-pointer"
                                        onClick={() => setExpandedProgram(expandedProgram === program.id ? null : program.id)}
                                    >
                                        <div className="flex items-center gap-3 mb-1">
                                            <h3 className="text-lg font-bold text-slate-900 truncate">{program.name}</h3>
                                            <span className="px-2 py-0.5 bg-slate-100 text-slate-600 rounded text-[10px] font-black uppercase tracking-wider">
                                                TIER {program.tier_level}
                                            </span>
                                        </div>
                                        <p className="text-sm text-slate-500 line-clamp-1">{program.description}</p>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <Button variant="ghost" size="icon" className="h-8 w-8 text-slate-400 hover:text-primary-600" onClick={() => { setActiveProgram(program); setProgramModalOpen(true); }}>
                                            <Edit2 className="w-3.5 h-3.5" />
                                        </Button>
                                        <Button variant="ghost" size="icon" className="h-8 w-8 text-slate-400 hover:text-rose-600" onClick={() => handleDeleteProgram(program.id)}>
                                            <Trash2 className="w-3.5 h-3.5" />
                                        </Button>
                                        <Button
                                            variant="ghost"
                                            size="icon"
                                            className="h-8 w-8 ml-2"
                                            onClick={() => setExpandedProgram(expandedProgram === program.id ? null : program.id)}
                                        >
                                            <ChevronRight className={`w-4 h-4 text-slate-400 transition-transform ${expandedProgram === program.id ? 'rotate-90' : ''}`} />
                                        </Button>
                                    </div>
                                </div>

                                <div className="mt-4 flex items-center gap-6 text-xs font-bold text-slate-500">
                                    <div className="flex items-center gap-1.5">
                                        <div className={`w-1.5 h-1.5 rounded-full ${program.is_active ? 'bg-emerald-500' : 'bg-slate-300'}`} />
                                        {program.is_active ? 'LIVE' : 'INACTIVE'}
                                    </div>
                                    <div className="flex items-center gap-1.5">
                                        Amount: ${program.min_amount?.toLocaleString() || '0'} - ${program.max_amount?.toLocaleString() || 'Unlimited'}
                                    </div>
                                </div>
                            </div>

                            {/* Rules Section */}
                            {expandedProgram === program.id && (
                                <div className="bg-slate-50/50 border-t border-slate-100 p-6 animate-in slide-in-from-top-2 duration-300">
                                    <div className="flex items-center justify-between mb-4">
                                        <h4 className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Eligibility Rules</h4>
                                        <Button
                                            variant="outline"
                                            size="sm"
                                            className="h-7 text-[10px] font-black uppercase px-2"
                                            onClick={() => { setTargetProgramId(program.id); setActiveRule(null); setRuleModalOpen(true); }}
                                        >
                                            <Plus className="w-3 h-3 mr-1" /> Add Rule
                                        </Button>
                                    </div>

                                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                                        {program.rules?.map((rule) => (
                                            <div key={rule.id} className="group relative flex items-start gap-3 p-3.5 rounded-2xl border border-slate-200 bg-white hover:border-primary-200 hover:shadow-sm transition-all">
                                                <div className="mt-1">
                                                    {rule.severity === 'REQUIRED' ? (
                                                        <ShieldCheck className="w-4 h-4 text-emerald-500" />
                                                    ) : (
                                                        <Info className="w-4 h-4 text-blue-500" />
                                                    )}
                                                </div>
                                                <div className="flex-1 min-w-0 pr-12">
                                                    <p className="text-sm font-bold text-slate-900 mb-1 leading-tight">
                                                        {rule.message_template}
                                                    </p>
                                                    <div className="flex flex-wrap items-center gap-2">
                                                        <span className={`text-[9px] font-black uppercase px-1.5 py-0.5 rounded ${rule.severity === 'REQUIRED' ? 'bg-emerald-100 text-emerald-800' : 'bg-blue-100 text-blue-800'}`}>
                                                            {rule.severity}
                                                        </span>
                                                        <span className="text-[9px] font-bold text-slate-400 uppercase">{rule.rule_type.replace(/_/g, ' ')}</span>
                                                        {rule.weight !== 1 && <span className="text-[9px] font-bold text-amber-600 bg-amber-50 px-1.5 py-0.5 rounded">{rule.weight}x Weight</span>}
                                                    </div>
                                                </div>

                                                <div className="absolute top-2 right-2 flex items-center opacity-0 group-hover:opacity-100 transition-opacity">
                                                    <Button variant="ghost" size="icon" className="h-7 w-7 text-slate-400 hover:text-primary-600" onClick={() => { setActiveRule(rule); setTargetProgramId(program.id); setRuleModalOpen(true); }}>
                                                        <Edit2 className="w-3 h-3" />
                                                    </Button>
                                                    <Button variant="ghost" size="icon" className="h-7 w-7 text-slate-400 hover:text-rose-600" onClick={() => handleDeleteRule(rule.id)}>
                                                        <Trash2 className="w-3 h-3" />
                                                    </Button>
                                                </div>
                                            </div>
                                        ))}

                                        {(!program.rules || program.rules.length === 0) && (
                                            <div className="col-span-full py-8 text-center bg-slate-100/50 rounded-2xl border border-dashed border-slate-200">
                                                <AlertTriangle className="w-8 h-8 text-slate-300 mx-auto mb-2" />
                                                <p className="text-xs font-bold text-slate-400 uppercase tracking-widest">No rules defined</p>
                                            </div>
                                        )}
                                    </div>
                                </div>
                            )}
                        </div>
                    ))}

                    {lender.programs.length === 0 && (
                        <div className="text-center py-20 bg-white rounded-3xl border border-dashed border-slate-200 shadow-sm">
                            <Layers className="w-12 h-12 text-slate-200 mx-auto mb-4" />
                            <h3 className="text-xl font-bold text-slate-900 mb-1">No Active Programs</h3>
                            <p className="text-slate-500 mb-8 max-w-sm mx-auto">This lender hasn't published any credit programs yet. Start by adding a new program and defining its logic.</p>
                            <Button onClick={() => { setActiveProgram(null); setProgramModalOpen(true); }} className="btn-primary">
                                <Plus className="w-4 h-4 mr-2" /> Create First Program
                            </Button>
                        </div>
                    )}
                </div>
            </div>

            {/* Modals */}
            <ProgramModal
                isOpen={programModalOpen}
                onClose={() => setProgramModalOpen(false)}
                onSuccess={fetchLender}
                lenderId={lender.id}
                program={activeProgram}
            />

            <RuleModal
                isOpen={ruleModalOpen}
                onClose={() => setRuleModalOpen(false)}
                onSuccess={fetchLender}
                programId={targetProgramId || 0}
                rule={activeRule}
            />
        </div>
    )
}
