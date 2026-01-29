import { useEffect } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import * as z from 'zod'
import { Dialog } from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Loader2 } from 'lucide-react'
import { lendersApi } from '@/services/api'
import { LenderProgram } from '@/types'

const programSchema = z.object({
    name: z.string().min(1, 'Name is required').max(255),
    tier_level: z.coerce.number().min(1, 'Tier level must be at least 1'),
    description: z.string().optional(),
    min_amount: z.coerce.number().min(0, 'Must be at least 0').optional(),
    max_amount: z.coerce.number().min(0, 'Must be at least 0').optional(),
    is_active: z.boolean().default(true)
})

type ProgramFormValues = z.infer<typeof programSchema>

interface ProgramModalProps {
    isOpen: boolean
    onClose: () => void
    onSuccess: () => void
    lenderId: number
    program?: LenderProgram | null
}

export function ProgramModal({ isOpen, onClose, onSuccess, lenderId, program }: ProgramModalProps) {
    const { register, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm<ProgramFormValues>({
        resolver: zodResolver(programSchema),
        defaultValues: {
            name: '',
            tier_level: 1,
            description: '',
            min_amount: 0,
            max_amount: 1000000,
            is_active: true
        }
    })

    useEffect(() => {
        if (program) {
            reset({
                name: program.name,
                tier_level: program.tier_level,
                description: program.description || '',
                min_amount: program.min_amount || 0,
                max_amount: program.max_amount || 0,
                is_active: program.is_active
            })
        } else {
            reset({
                name: '',
                tier_level: 1,
                description: '',
                min_amount: 0,
                max_amount: 1000000,
                is_active: true
            })
        }
    }, [program, reset, isOpen])

    const onSubmit = async (data: ProgramFormValues) => {
        try {
            if (program) {
                await lendersApi.updateProgram(program.id, data)
            } else {
                await lendersApi.createProgram(lenderId, { ...data, lender_id: lenderId })
            }
            onSuccess()
            onClose()
        } catch (error) {
            console.error('Failed to save program:', error)
            alert('Failed to save program. Please check the logs.')
        }
    }

    return (
        <Dialog
            isOpen={isOpen}
            onClose={onClose}
            title={program ? 'Edit Program' : 'Add New Program'}
        >
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
                <div className="space-y-2">
                    <Label htmlFor="name">Program Name</Label>
                    <Input id="name" {...register('name')} placeholder="e.g. Equipment Finance Tier 1" />
                    {errors.name && <p className="text-xs text-rose-500 font-medium">{errors.name.message}</p>}
                </div>

                <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                        <Label htmlFor="tier_level">Tier Level</Label>
                        <Input id="tier_level" type="number" {...register('tier_level')} />
                        {errors.tier_level && <p className="text-xs text-rose-500 font-medium">{errors.tier_level.message}</p>}
                    </div>
                </div>

                <div className="space-y-2">
                    <Label htmlFor="description">Description</Label>
                    <Input id="description" {...register('description')} placeholder="Program details..." />
                </div>

                <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                        <Label htmlFor="min_amount">Min Amount ($)</Label>
                        <Input id="min_amount" type="number" {...register('min_amount')} />
                    </div>
                    <div className="space-y-2">
                        <Label htmlFor="max_amount">Max Amount ($)</Label>
                        <Input id="max_amount" type="number" {...register('max_amount')} />
                    </div>
                </div>

                <div className="flex items-center gap-2 pt-2">
                    <input type="checkbox" id="is_active" {...register('is_active')} className="rounded border-slate-300 text-primary-600 focus:ring-primary-500" />
                    <Label htmlFor="is_active">Active and eligible for matching</Label>
                </div>

                <div className="flex justify-end gap-3 pt-6 border-t border-slate-100 mt-6">
                    <Button variant="outline" type="button" onClick={onClose}>
                        Cancel
                    </Button>
                    <Button type="submit" disabled={isSubmitting}>
                        {isSubmitting ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : null}
                        {program ? 'Save Changes' : 'Create Program'}
                    </Button>
                </div>
            </form>
        </Dialog>
    )
}
