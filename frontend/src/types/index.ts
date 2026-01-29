export interface Business {
    id: number
    name: string
    industry?: string
    state: string
    years_in_business: number
    annual_revenue: number
    entity_type?: string
    created_at: string
    updated_at: string
}

export interface PersonalGuarantor {
    id: number
    business_id: number
    name: string
    ownership_percentage?: number
    fico_score?: number
    bankruptcy_flag: boolean
    chargeoff_flag: boolean
    delinquency_count: number
    years_at_residence?: number
    homeownership_status?: string
    created_at: string
    updated_at: string
}

export interface BusinessCredit {
    id: number
    business_id: number
    paynet_score?: number
    transunion_score?: number
    tradeline_count: number
    derogatory_count: number
    created_at: string
    updated_at: string
}

export interface LoanRequest {
    id: number
    business_id: number
    amount: number
    term_months: number
    equipment_type: string
    equipment_year?: number
    equipment_cost?: number
    equipment_condition?: string
    use_case?: string
    status: string
    equipment_age: number
    ltv_ratio: number
    created_at: string
    updated_at: string
}

export interface ApplicationDetail {
    business: Business
    guarantors: PersonalGuarantor[]
    business_credit?: BusinessCredit
    loan_request: LoanRequest
}

export interface Lender {
    id: number
    name: string
    description?: string
    contact_info?: string
    is_active: boolean
    created_at: string
    updated_at: string
}

export interface LenderProgram {
    id: number
    lender_id: number
    name: string
    tier_level: number
    description?: string
    min_amount?: number
    max_amount?: number
    is_active: boolean
    created_at: string
    updated_at: string
}

export interface PolicyRule {
    id: number
    program_id: number
    rule_type: string
    severity: string
    value_numeric?: number
    value_text?: string
    value_list?: any[]
    operator?: string
    message_template: string
    weight: number
    is_active: boolean
    created_at: string
    updated_at: string
}

export interface MatchRun {
    id: number
    loan_request_id: number
    status: string
    started_at: string
    completed_at?: string
    error_message?: string
    attempt_count: number
    created_at: string
    updated_at: string
}

export interface MatchResult {
    id: number
    match_run_id: number
    lender_id: number
    program_id?: number
    is_eligible: boolean
    fit_score: number
    reasons_met: Array<{
        rule_type: string
        message: string
        severity: string
    }>
    reasons_failed: Array<{
        rule_type: string
        message: string
        severity: string
    }>
    evaluated_at: string
    lender_name: string
    program_name?: string
}
