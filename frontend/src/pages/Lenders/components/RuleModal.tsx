import { useEffect, useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import * as z from 'zod'
import { Dialog } from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Loader2, Plus, X } from 'lucide-react'
import { lendersApi } from '@/services/api'
import { PolicyRule } from '@/types'

const ruleSchema = z.object({
    rule_type: z.string().min(1, 'Rule type is required'),
    severity: z.string().min(1, 'Severity is required'),
    operator: z.string().optional(),
    value_numeric: z.coerce.number().optional(),
    value_text: z.string().optional(),
    message_template: z.string().min(1, 'Message is required'),
    weight: z.coerce.number().min(0).default(1.0),
    is_active: z.boolean().default(true)
})

type RuleFormValues = z.infer<typeof ruleSchema>

interface RuleModalProps {
    isOpen: boolean
    onClose: () => void
    onSuccess: () => void
    programId: number
    rule?: PolicyRule | null
}

const RULE_TYPES = [
    "MIN_FICO", "MIN_PAYNET", "MIN_TRANSUNION", "MIN_YEARS_IN_BUSINESS", "MIN_REVENUE",
    "LOAN_AMOUNT_RANGE", "TERM_RANGE", "EQUIPMENT_TYPE_ALLOWED", "EQUIPMENT_AGE_MAX",
    "STATE_ALLOWED", "STATE_EXCLUDED", "INDUSTRY_EXCLUDED", "NO_BANKRUPTCY",
    "HOMEOWNERSHIP_REQUIRED", "MIN_DOWN_PAYMENT"
]

const OPERATORS = [">=", "<=", "==", "IN", "NOT_IN", "BETWEEN"]

export function RuleModal({ isOpen, onClose, onSuccess, programId, rule }: RuleModalProps) {
    const [listValues, setListValues] = useState<string[]>([])
    const [newListItem, setNewListItem] = useState('')

    const { register, handleSubmit, reset, watch, formState: { errors, isSubmitting } } = useForm<RuleFormValues>({
        resolver: zodResolver(ruleSchema),
        defaultValues: {
            rule_type: 'MIN_FICO',
            severity: 'REQUIRED',
            operator: '>=',
            value_numeric: 0,
            value_text: '',
            message_template: '',
            weight: 1.0,
            is_active: true
        }
    })

    const selectedType = watch('rule_type')

    useEffect(() => {
        if (rule) {
            reset({
                rule_type: rule.rule_type,
                severity: rule.severity,
                operator: rule.operator || '>=',
                value_numeric: rule.value_numeric || 0,
                value_text: rule.value_text || '',
                message_template: rule.message_template,
                weight: rule.weight,
                is_active: rule.is_active
            })
            setListValues(rule.value_list || [])
        } else {
            reset({
                rule_type: 'MIN_FICO',
                severity: 'REQUIRED',
                operator: '>=',
                value_numeric: 0,
                value_text: '',
                message_template: '',
                weight: 1.0,
                is_active: true
            })
            setListValues([])
        }
    }, [rule, reset, isOpen])

    const addListItem = () => {
        if (newListItem && !listValues.includes(newListItem)) {
            setListValues([...listValues, newListItem])
            setNewListItem('')
        }
    }

    const removeListItem = (item: string) => {
        setListValues(listValues.filter(v => v !== item))
    }

    const onSubmit = async (data: RuleFormValues) => {
        try {
            const payload = {
                ...data,
                program_id: programId,
                value_list: listValues.length > 0 ? listValues : null
            }

            if (rule) {
                await lendersApi.updateRule(rule.id, payload)
            } else {
                await lendersApi.createRule(programId, payload)
            }
            onSuccess()
            onClose()
        } catch (error) {
            console.error('Failed to save rule:', error)
            alert('Failed to save rule. Please check input.')
        }
    }

    const isListType = selectedType.includes('ALLOWED') || selectedType.includes('EXCLUDED')

    return (
        <Dialog
            isOpen={isOpen}
            onClose={onClose}
            title={rule ? 'Edit Eligibility Rule' : 'Add Eligibility Rule'}
            className="max-w-xl"
        >
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                        <Label htmlFor="rule_type">Rule Type</Label>
                        <select
                            id="rule_type"
                            {...register('rule_type')}
                            className="w-full h-11 px-3 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-primary-500 bg-white text-sm"
                        >
                            {RULE_TYPES.map(t => (
                                <option key={t} value={t}>{t.replace(/_/g, ' ')}</option>
                            ))}
                        </select>
                    </div>
                    <div className="space-y-2">
                        <Label htmlFor="severity">Severity</Label>
                        <select
                            id="severity"
                            {...register('severity')}
                            className="w-full h-11 px-3 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-primary-500 bg-white text-sm"
                        >
                            <option value="REQUIRED">REQUIRED (Hard Fail)</option>
                            <option value="PREFERRED">PREFERRED (Soft Fail)</option>
                        </select>
                    </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                        <Label htmlFor="operator">Operator</Label>
                        <select
                            id="operator"
                            {...register('operator')}
                            className="w-full h-11 px-3 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-primary-500 bg-white text-sm"
                        >
                            {OPERATORS.map(o => (
                                <option key={o} value={o}>{o}</option>
                            ))}
                        </select>
                    </div>
                    {!isListType && (
                        <div className="space-y-2">
                            <Label htmlFor="value_numeric">Numeric Value</Label>
                            <Input id="value_numeric" type="number" step="any" {...register('value_numeric')} />
                        </div>
                    )}
                </div>

                {isListType && (
                    <div className="space-y-2">
                        <Label>List Values (States, Industries, etc.)</Label>
                        <div className="flex gap-2">
                            <Input
                                value={newListItem}
                                onChange={e => setNewListItem(e.target.value)}
                                placeholder="Add value..."
                                onKeyPress={e => e.key === 'Enter' && (e.preventDefault(), addListItem())}
                            />
                            <Button type="button" variant="outline" size="icon" onClick={addListItem}>
                                <Plus className="w-4 h-4" />
                            </Button>
                        </div>
                        <div className="flex flex-wrap gap-2 mt-2">
                            {listValues.map(v => (
                                <span key={v} className="inline-flex items-center gap-1 px-2 py-1 bg-slate-100 rounded-lg text-xs font-semibold text-slate-700">
                                    {v}
                                    <X className="w-3 h-3 cursor-pointer hover:text-rose-500" onClick={() => removeListItem(v)} />
                                </span>
                            ))}
                        </div>
                    </div>
                )}

                <div className="space-y-2">
                    <Label htmlFor="message_template">Display Message</Label>
                    <Input id="message_template" {...register('message_template')} placeholder="e.g. Minimum 680 FICO score required" />
                    {errors.message_template && <p className="text-xs text-rose-500 font-medium">{errors.message_template.message}</p>}
                </div>

                <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                        <Label htmlFor="weight">Fit Score Weight</Label>
                        <Input id="weight" type="number" step="0.1" {...register('weight')} />
                    </div>
                </div>

                <div className="flex justify-end gap-3 pt-6 border-t border-slate-100 mt-6">
                    <Button variant="outline" type="button" onClick={onClose}>
                        Cancel
                    </Button>
                    <Button type="submit" disabled={isSubmitting}>
                        {isSubmitting ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : null}
                        {rule ? 'Save Changes' : 'Add Rule'}
                    </Button>
                </div>
            </form>
        </Dialog>
    )
}
