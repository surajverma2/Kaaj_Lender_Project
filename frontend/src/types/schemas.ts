import { z } from 'zod'

export const businessInfoSchema = z.object({
    name: z.string().min(2, "Business name is required"),
    industry: z.string().optional(),
    state: z.string().length(2, "Use 2-letter state code").toUpperCase(),
    years_in_business: z.coerce.number().min(0, "Must be positive"),
    annual_revenue: z.coerce.number().min(0, "Must be positive"),
    entity_type: z.string().optional(),
})

export const guarantorSchema = z.object({
    name: z.string().min(2, "Name is required"),
    fico_score: z.coerce.number().min(300).max(850).optional(),
    ownership_percentage: z.coerce.number().min(0).max(100).optional(),
    bankruptcy_flag: z.boolean().default(false),
    chargeoff_flag: z.boolean().default(false),
    delinquency_count: z.coerce.number().min(0).default(0),
    homeownership_status: z.enum(['OWN', 'RENT', 'OTHER']).optional(),
})

export const loanRequestSchema = z.object({
    amount: z.coerce.number().min(1000, "Minimum amount is $1,000"),
    term_months: z.coerce.number().min(1, "Term must be at least 1 month"),
    equipment_type: z.string().min(2, "Equipment type is required"),
    equipment_cost: z.coerce.number().optional(),
    use_case: z.string().optional(),
})

export const businessCreditSchema = z.object({
    paynet_score: z.coerce.number().min(0).max(1000).optional().default(0),
    transunion_score: z.coerce.number().min(0).max(1000).optional().default(0),
    tradeline_count: z.coerce.number().min(0).default(0),
    derogatory_count: z.coerce.number().min(0).default(0),
})

export const applicationSchema = z.object({
    business: businessInfoSchema,
    guarantors: z.array(guarantorSchema).min(1, "At least one guarantor is required"),
    loan_request: loanRequestSchema,
    business_credit: businessCreditSchema,
})

export type ApplicationFormData = z.infer<typeof applicationSchema>
