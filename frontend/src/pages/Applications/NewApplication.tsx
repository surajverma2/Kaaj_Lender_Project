import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useForm, useFieldArray } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { applicationSchema, ApplicationFormData } from '../../types/schemas'
import { Button } from '../../components/ui/button'
import { Input } from '../../components/ui/input'
import { Label } from '../../components/ui/label'
import { Checkbox } from '../../components/ui/checkbox'
import { applicationsApi, underwritingApi } from '../../services/api'
import { ChevronRight, ChevronLeft, Plus, Trash2, Loader2, CheckCircle2 } from 'lucide-react'

const STEPS = [
    { id: 'business', title: 'Business Info' },
    { id: 'guarantors', title: 'Guarantors' },
    { id: 'loan', title: 'Loan Details' },
    { id: 'review', title: 'Review' }
]

export default function NewApplication() {
    const [step, setStep] = useState(0)
    const [isSubmitting, setIsSubmitting] = useState(false)
    const [submitError, setSubmitError] = useState<string | null>(null)
    const navigate = useNavigate()

    const {
        register,
        control,
        handleSubmit,
        watch,
        trigger,
        formState: { errors }
    } = useForm<ApplicationFormData>({
        resolver: zodResolver(applicationSchema),
        defaultValues: {
            business: {
                name: '',
                industry: '',
                state: '',
                years_in_business: 0,
                annual_revenue: 0,
                entity_type: 'LLC'
            },
            guarantors: [
                {
                    name: '',
                    fico_score: 700,
                    ownership_percentage: 100,
                    bankruptcy_flag: false,
                    chargeoff_flag: false,
                    delinquency_count: 0,
                    homeownership_status: 'OWN'
                }
            ],
            loan_request: {
                amount: 50000,
                term_months: 36,
                equipment_type: '',
                equipment_cost: 0,
                use_case: ''
            },
            business_credit: {
                paynet_score: 650,
                transunion_score: 650,
                tradeline_count: 5,
                derogatory_count: 0
            }
        }
    })

    const { fields, append, remove } = useFieldArray({
        control,
        name: "guarantors"
    })

    const nextStep = async () => {
        let isValid = false
        if (step === 0) isValid = await trigger('business')
        else if (step === 1) isValid = await trigger('guarantors')
        else if (step === 2) isValid = await trigger(['loan_request', 'business_credit'])
        else isValid = true

        if (isValid) setStep(s => Math.min(s + 1, STEPS.length - 1))
    }

    const prevStep = () => setStep(s => Math.max(s - 1, 0))

    const onSubmit = async (data: ApplicationFormData) => {
        setIsSubmitting(true)
        setSubmitError(null)
        try {
            // 1. Create Application (which handles business, loan request, and guarantors in backend)
            // Note: Our API backend /applications POST expects a specific structure.
            // Let's verify what the backend expects. Based on schema:
            // BusinessCreate, LoanRequestCreate, List[GuarantorCreate]

            const response = await applicationsApi.create(data)
            const loanRequestId = response.data.id

            // 2. Start Underwriting
            await underwritingApi.start(loanRequestId)

            // 3. Navigate to results
            navigate(`/applications/${loanRequestId}/results`)
        } catch (error: any) {
            console.error('Submission failed:', error)
            setSubmitError(error.response?.data?.detail || 'Failed to submit application. Please check your inputs.')
        } finally {
            setIsSubmitting(false)
        }
    }

    const formData = watch()

    return (
        <div className="max-w-4xl mx-auto pb-20">
            <div className="flex items-center justify-between mb-8">
                <div>
                    <h1 className="text-2xl font-bold text-slate-900">New Loan Application</h1>
                    <p className="text-slate-500 mt-1">Fill out the details below to find the best lender match.</p>
                </div>
                <div className="flex items-center gap-2">
                    {STEPS.map((s, i) => (
                        <React.Fragment key={s.id}>
                            <div className={`flex items-center justify-center w-8 h-8 rounded-full text-sm font-semibold ${step === i ? 'bg-primary-600 text-white shadow-md shadow-primary-200' :
                                step > i ? 'bg-emerald-500 text-white' : 'bg-slate-200 text-slate-500'
                                }`}>
                                {step > i ? <CheckCircle2 className="w-5 h-5" /> : i + 1}
                            </div>
                            {i < STEPS.length - 1 && (
                                <div className={`w-8 h-0.5 ${step > i ? 'bg-emerald-500' : 'bg-slate-200'}`} />
                            )}
                        </React.Fragment>
                    ))}
                </div>
            </div>

            <div className="card shadow-lg border-slate-100">
                <form onSubmit={handleSubmit(onSubmit)}>
                    {/* Step 1: Business Information */}
                    {step === 0 && (
                        <div className="space-y-6 animate-in fade-in duration-300">
                            <div>
                                <h2 className="text-lg font-semibold mb-4 text-slate-800">Business Details</h2>
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                    <div className="space-y-2">
                                        <Label htmlFor="biz-name">Company Name</Label>
                                        <Input id="biz-name" {...register('business.name')} placeholder="Acme Corp" />
                                        {errors.business?.name && <p className="text-xs text-red-500">{errors.business.name.message}</p>}
                                    </div>
                                    <div className="space-y-2">
                                        <Label htmlFor="biz-industry">Industry</Label>
                                        <Input id="biz-industry" {...register('business.industry')} placeholder="Construction" />
                                    </div>
                                    <div className="space-y-2">
                                        <Label htmlFor="biz-state">State (2-letter)</Label>
                                        <Input id="biz-state" {...register('business.state')} placeholder="NY" maxLength={2} />
                                        {errors.business?.state && <p className="text-xs text-red-500">{errors.business.state.message}</p>}
                                    </div>
                                    <div className="space-y-2">
                                        <Label htmlFor="biz-yib">Years in Business</Label>
                                        <Input id="biz-yib" type="number" {...register('business.years_in_business')} />
                                        {errors.business?.years_in_business && <p className="text-xs text-red-500">{errors.business.years_in_business.message}</p>}
                                    </div>
                                    <div className="space-y-2">
                                        <Label htmlFor="biz-rev">Annual Revenue ($)</Label>
                                        <Input id="biz-rev" type="number" {...register('business.annual_revenue')} />
                                        {errors.business?.annual_revenue && <p className="text-xs text-red-500">{errors.business.annual_revenue.message}</p>}
                                    </div>
                                    <div className="space-y-2">
                                        <Label htmlFor="biz-type">Entity Type</Label>
                                        <select
                                            id="biz-type"
                                            {...register('business.entity_type')}
                                            className="w-full px-3 py-2 border border-slate-200 rounded-md bg-white text-sm focus:ring-2 focus:ring-slate-950 outline-none"
                                        >
                                            <option value="LLC">LLC</option>
                                            <option value="Corporation">Corporation</option>
                                            <option value="Sole Proprietor">Sole Proprietor</option>
                                            <option value="Partnership">Partnership</option>
                                        </select>
                                    </div>
                                </div>
                            </div>
                        </div>
                    )}

                    {/* Step 2: Guarantors */}
                    {step === 1 && (
                        <div className="space-y-6 animate-in fade-in duration-300">
                            <div className="flex items-center justify-between mb-4">
                                <h2 className="text-lg font-semibold text-slate-800">Personal Guarantors</h2>
                                <Button type="button" variant="outline" size="sm" onClick={() => append({
                                    name: '',
                                    fico_score: 700,
                                    ownership_percentage: 0,
                                    bankruptcy_flag: false,
                                    chargeoff_flag: false,
                                    delinquency_count: 0,
                                    homeownership_status: 'OWN'
                                })}>
                                    <Plus className="w-4 h-4 mr-1" /> Add Guarantor
                                </Button>
                            </div>

                            {fields.map((field, index) => (
                                <div key={field.id} className="p-4 border border-slate-100 rounded-xl bg-slate-50 relative mb-6">
                                    {index > 0 && (
                                        <button
                                            type="button"
                                            onClick={() => remove(index)}
                                            className="absolute top-4 right-4 text-slate-400 hover:text-red-500 transition-colors"
                                        >
                                            <Trash2 className="w-4 h-4" />
                                        </button>
                                    )}
                                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                        <div className="space-y-2">
                                            <Label>Full Name</Label>
                                            <Input {...register(`guarantors.${index}.name`)} placeholder="John Doe" />
                                            {errors.guarantors?.[index]?.name && <p className="text-xs text-red-500">{errors.guarantors[index]?.name?.message}</p>}
                                        </div>
                                        <div className="space-y-2">
                                            <Label>FICO Score</Label>
                                            <Input type="number" {...register(`guarantors.${index}.fico_score`)} placeholder="700" />
                                            {errors.guarantors?.[index]?.fico_score && <p className="text-xs text-red-500">{errors.guarantors[index]?.fico_score?.message}</p>}
                                        </div>
                                        <div className="space-y-2">
                                            <Label>Ownership %</Label>
                                            <Input type="number" {...register(`guarantors.${index}.ownership_percentage`)} placeholder="100" />
                                        </div>
                                        <div className="space-y-2">
                                            <Label>Home Status</Label>
                                            <select
                                                {...register(`guarantors.${index}.homeownership_status`)}
                                                className="w-full px-3 py-2 border border-slate-200 rounded-md bg-white text-sm focus:ring-2 focus:ring-slate-950 outline-none"
                                            >
                                                <option value="OWN">Own</option>
                                                <option value="RENT">Rent</option>
                                                <option value="OTHER">Other</option>
                                            </select>
                                        </div>
                                        <div className="flex items-center gap-6 pt-2">
                                            <div className="flex items-center space-x-2">
                                                <Checkbox id={`bk-${index}`} {...register(`guarantors.${index}.bankruptcy_flag`)} />
                                                <Label htmlFor={`bk-${index}`} className="font-normal">Prior Bankruptcy</Label>
                                            </div>
                                            <div className="flex items-center space-x-2">
                                                <Checkbox id={`co-${index}`} {...register(`guarantors.${index}.chargeoff_flag`)} />
                                                <Label htmlFor={`co-${index}`} className="font-normal">Prior Chargeoff</Label>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}

                    {/* Step 3: Loan Details */}
                    {step === 2 && (
                        <div className="space-y-6 animate-in fade-in duration-300">
                            <h2 className="text-lg font-semibold mb-4 text-slate-800">Loan & Equipment Details</h2>
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                <div className="space-y-2">
                                    <Label htmlFor="loan-amount">Requested Amount ($)</Label>
                                    <Input id="loan-amount" type="number" {...register('loan_request.amount')} />
                                    {errors.loan_request?.amount && <p className="text-xs text-red-500">{errors.loan_request.amount.message}</p>}
                                </div>
                                <div className="space-y-2">
                                    <Label htmlFor="loan-term">Term (Months)</Label>
                                    <Input id="loan-term" type="number" {...register('loan_request.term_months')} />
                                    {errors.loan_request?.term_months && <p className="text-xs text-red-500">{errors.loan_request.term_months.message}</p>}
                                </div>
                                <div className="space-y-2">
                                    <Label htmlFor="eq-type">Equipment Type</Label>
                                    <Input id="eq-type" {...register('loan_request.equipment_type')} placeholder="Tractor, CNC Machine, etc." />
                                    {errors.loan_request?.equipment_type && <p className="text-xs text-red-500">{errors.loan_request.equipment_type.message}</p>}
                                </div>
                                <div className="space-y-2">
                                    <Label htmlFor="eq-cost">Equipment Cost ($)</Label>
                                    <Input id="eq-cost" type="number" {...register('loan_request.equipment_cost')} />
                                </div>

                                <div className="md:col-span-2 border-t border-slate-100 pt-6 mt-2">
                                    <h3 className="text-sm font-bold text-slate-400 uppercase tracking-wider mb-4">Business Credit Info</h3>
                                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                        <div className="space-y-2">
                                            <Label htmlFor="paynet">PayNet Score</Label>
                                            <Input id="paynet" type="number" {...register('business_credit.paynet_score')} />
                                        </div>
                                        <div className="space-y-2">
                                            <Label htmlFor="tu-score">TransUnion Score</Label>
                                            <Input id="tu-score" type="number" {...register('business_credit.transunion_score')} />
                                        </div>
                                    </div>
                                </div>

                                <div className="md:col-span-2 space-y-2">
                                    <Label htmlFor="use-case">Use of Funds / Notes</Label>
                                    <textarea
                                        id="use-case"
                                        {...register('loan_request.use_case')}
                                        className="w-full px-3 py-2 border border-slate-200 rounded-md bg-white text-sm focus:ring-2 focus:ring-slate-950 outline-none min-h-[100px]"
                                        placeholder="Briefly describe how the funds will be used..."
                                    />
                                </div>
                            </div>
                        </div>
                    )}

                    {/* Step 4: Review */}
                    {step === 3 && (
                        <div className="space-y-6 animate-in fade-in duration-300">
                            <h2 className="text-lg font-semibold mb-4 text-slate-800">Review Application</h2>

                            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                                <div className="space-y-4">
                                    <div className="bg-slate-50 p-4 rounded-xl">
                                        <h3 className="text-sm font-bold text-slate-500 uppercase tracking-wider mb-2">Business</h3>
                                        <p className="font-semibold text-slate-900">{formData.business.name}</p>
                                        <p className="text-sm text-slate-600">{formData.business.industry} • {formData.business.state}</p>
                                        <p className="text-sm text-slate-600">${formData.business.annual_revenue.toLocaleString()} Revenue</p>
                                    </div>
                                    <div className="bg-slate-50 p-4 rounded-xl">
                                        <h3 className="text-sm font-bold text-slate-500 uppercase tracking-wider mb-2">Loan Request</h3>
                                        <p className="font-semibold text-slate-900">${formData.loan_request.amount.toLocaleString()}</p>
                                        <p className="text-sm text-slate-600">{formData.loan_request.term_months} Months • {formData.loan_request.equipment_type}</p>
                                    </div>
                                </div>
                                <div className="space-y-4">
                                    <div className="bg-slate-50 p-4 rounded-xl">
                                        <h3 className="text-sm font-bold text-slate-500 uppercase tracking-wider mb-2">Guarantors</h3>
                                        {formData.guarantors.map((g, i) => (
                                            <div key={i} className="mb-2 last:mb-0 pb-2 last:pb-0 border-b border-slate-200 last:border-0">
                                                <p className="font-medium text-slate-800">{g.name} ({g.ownership_percentage}%)</p>
                                                <p className="text-xs text-slate-500">FICO: {g.fico_score} • BK: {g.bankruptcy_flag ? 'Yes' : 'No'}</p>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            </div>

                            {submitError && (
                                <div className="bg-red-50 border border-red-100 p-4 rounded-xl text-red-700 text-sm">
                                    {submitError}
                                </div>
                            )}
                        </div>
                    )}

                    {/* Navigation Footer */}
                    <div className="flex items-center justify-between mt-10 pt-6 border-t border-slate-100">
                        <Button
                            type="button"
                            variant="ghost"
                            onClick={prevStep}
                            disabled={step === 0 || isSubmitting}
                            className="text-slate-500"
                        >
                            <ChevronLeft className="w-4 h-4 mr-1" /> Back
                        </Button>

                        {step < STEPS.length - 1 ? (
                            <Button type="button" onClick={nextStep} className="bg-primary-600 hover:bg-primary-700">
                                Next <ChevronRight className="w-4 h-4 ml-1" />
                            </Button>
                        ) : (
                            <Button
                                type="submit"
                                disabled={isSubmitting}
                                className="bg-emerald-600 hover:bg-emerald-700 min-w-[140px]"
                            >
                                {isSubmitting ? (
                                    <>
                                        <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                                        Submitting...
                                    </>
                                ) : (
                                    'Submit Application'
                                )}
                            </Button>
                        )}
                    </div>
                </form>
            </div>
        </div>
    )
}
