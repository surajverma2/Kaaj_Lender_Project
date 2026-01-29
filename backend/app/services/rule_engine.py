from typing import Optional, Dict, Any
from dataclasses import dataclass
from app.models.rule import PolicyRule, RuleType, RuleSeverity


@dataclass
class ApplicationContext:
    """Context containing all application data for rule evaluation"""
    # Business
    business_name: str
    industry: Optional[str]
    state: str
    years_in_business: float
    annual_revenue: float
    entity_type: Optional[str]
    
    # Personal Guarantor (primary)
    guarantor_fico: Optional[int]
    guarantor_bankruptcy: bool
    guarantor_chargeoff: bool
    guarantor_delinquencies: int
    guarantor_homeownership: Optional[str]
    guarantor_years_at_residence: Optional[float]
    
    # Business Credit
    paynet_score: Optional[int]
    transunion_score: Optional[int]
    tradeline_count: int
    business_derogatory_count: int
    
    # Loan Request
    loan_amount: float
    term_months: int
    equipment_type: str
    equipment_year: Optional[int]
    equipment_age: int
    equipment_cost: Optional[float]
    equipment_condition: Optional[str]
    ltv_ratio: float


@dataclass
class RuleResult:
    """Result of evaluating a single rule"""
    passed: bool
    message: str
    weight: float
    severity: RuleSeverity
    rule_type: RuleType


class RuleEvaluator:
    """Base class for rule evaluators"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        """Evaluate a rule against application context"""
        raise NotImplementedError


class MinFicoEvaluator(RuleEvaluator):
    """Evaluate minimum FICO score requirement"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        min_fico = rule.value_numeric
        actual_fico = context.guarantor_fico
        
        if actual_fico is None:
            return RuleResult(
                passed=False,
                message=f"FICO score not provided (minimum required: {int(min_fico)})",
                weight=rule.weight,
                severity=rule.severity,
                rule_type=rule.rule_type
            )
        
        passed = actual_fico >= min_fico
        
        if passed:
            message = f"PASS: FICO score {actual_fico} meets minimum requirement of {int(min_fico)}"
        else:
            message = f"FAIL: FICO score {actual_fico} below minimum requirement of {int(min_fico)}"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class MinPaynetEvaluator(RuleEvaluator):
    """Evaluate minimum PayNet score requirement"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        min_paynet = rule.value_numeric
        actual_paynet = context.paynet_score
        
        if actual_paynet is None:
            return RuleResult(
                passed=False,
                message=f"FAIL: PayNet score not provided (minimum required: {int(min_paynet)})",
                weight=rule.weight,
                severity=rule.severity,
                rule_type=rule.rule_type
            )
        
        passed = actual_paynet >= min_paynet
        
        if passed:
            message = f"PASS: PayNet score {actual_paynet} meets minimum requirement of {int(min_paynet)}"
        else:
            message = f"FAIL: PayNet score {actual_paynet} below minimum requirement of {int(min_paynet)}"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class MinTransunionEvaluator(RuleEvaluator):
    """Evaluate minimum Transunion score requirement"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        min_transunion = rule.value_numeric
        actual_transunion = context.transunion_score
        
        if actual_transunion is None:
            return RuleResult(
                passed=False,
                message=f"FAIL: Transunion score not provided (minimum required: {int(min_transunion)})",
                weight=rule.weight,
                severity=rule.severity,
                rule_type=rule.rule_type
            )
        
        passed = actual_transunion >= min_transunion
        
        if passed:
            message = f"PASS: Transunion score {actual_transunion} meets minimum requirement of {int(min_transunion)}"
        else:
            message = f"FAIL: Transunion score {actual_transunion} below minimum requirement of {int(min_transunion)}"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class MinYearsInBusinessEvaluator(RuleEvaluator):
    """Evaluate minimum years in business requirement"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        min_years = rule.value_numeric
        actual_years = context.years_in_business
        
        passed = actual_years >= min_years
        
        if passed:
            message = f"PASS: {actual_years} years in business meets minimum of {min_years} years"
        else:
            message = f"FAIL: {actual_years} years in business below minimum of {min_years} years"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class MinRevenueEvaluator(RuleEvaluator):
    """Evaluate minimum annual revenue requirement"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        min_revenue = rule.value_numeric
        actual_revenue = context.annual_revenue
        
        passed = actual_revenue >= min_revenue
        
        if passed:
            message = f"PASS: Annual revenue ${actual_revenue:,.0f} meets minimum of ${min_revenue:,.0f}"
        else:
            message = f"FAIL: Annual revenue ${actual_revenue:,.0f} below minimum of ${min_revenue:,.0f}"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class LoanAmountRangeEvaluator(RuleEvaluator):
    """Evaluate loan amount within allowed range"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        # value_list should contain [min, max]
        amount_range = rule.value_list
        if not amount_range or len(amount_range) != 2:
            return RuleResult(
                passed=False,
                message="FAIL: Invalid loan amount range configuration",
                weight=rule.weight,
                severity=rule.severity,
                rule_type=rule.rule_type
            )
        
        min_amount, max_amount = amount_range
        actual_amount = context.loan_amount
        
        passed = min_amount <= actual_amount <= max_amount
        
        if passed:
            message = f"PASS: Loan amount ${actual_amount:,.0f} within range ${min_amount:,.0f} - ${max_amount:,.0f}"
        else:
            message = f"FAIL: Loan amount ${actual_amount:,.0f} outside allowed range ${min_amount:,.0f} - ${max_amount:,.0f}"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class TermRangeEvaluator(RuleEvaluator):
    """Evaluate loan term within allowed range"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        # value_list should contain [min, max]
        term_range = rule.value_list
        if not term_range or len(term_range) != 2:
            return RuleResult(
                passed=False,
                message="FAIL: Invalid term range configuration",
                weight=rule.weight,
                severity=rule.severity,
                rule_type=rule.rule_type
            )
        
        min_term, max_term = term_range
        actual_term = context.term_months
        
        passed = min_term <= actual_term <= max_term
        
        if passed:
            message = f"PASS: Loan term {actual_term} months within range {min_term}-{max_term} months"
        else:
            message = f"FAIL: Loan term {actual_term} months outside allowed range {min_term}-{max_term} months"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class EquipmentTypeEvaluator(RuleEvaluator):
    """Evaluate equipment type is in allowed list"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        allowed_types = rule.value_list or []
        actual_type = context.equipment_type
        
        # Case-insensitive comparison
        allowed_types_lower = [t.lower() for t in allowed_types]
        passed = actual_type.lower() in allowed_types_lower
        
        if passed:
            message = f"PASS: Equipment type '{actual_type}' is allowed"
        else:
            message = f"FAIL: Equipment type '{actual_type}' not in allowed types: {', '.join(allowed_types)}"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class EquipmentAgeMaxEvaluator(RuleEvaluator):
    """Evaluate equipment age is within maximum"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        max_age = rule.value_numeric
        actual_age = context.equipment_age
        
        passed = actual_age <= max_age
        
        if passed:
            message = f"PASS: Equipment age {actual_age} years within maximum of {int(max_age)} years"
        else:
            message = f"FAIL: Equipment age {actual_age} years exceeds maximum of {int(max_age)} years"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class StateAllowedEvaluator(RuleEvaluator):
    """Evaluate state is in allowed list"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        allowed_states = rule.value_list or []
        actual_state = context.state
        
        # Case-insensitive comparison
        allowed_states_upper = [s.upper() for s in allowed_states]
        passed = actual_state.upper() in allowed_states_upper
        
        if passed:
            message = f"PASS: State '{actual_state}' is allowed"
        else:
            message = f"FAIL: State '{actual_state}' not in allowed states: {', '.join(allowed_states)}"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class StateExcludedEvaluator(RuleEvaluator):
    """Evaluate state is not in excluded list"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        excluded_states = rule.value_list or []
        actual_state = context.state
        
        # Case-insensitive comparison
        excluded_states_upper = [s.upper() for s in excluded_states]
        passed = actual_state.upper() not in excluded_states_upper
        
        if passed:
            message = f"PASS: State '{actual_state}' is not excluded"
        else:
            message = f"FAIL: State '{actual_state}' is excluded (not allowed: {', '.join(excluded_states)})"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class IndustryExcludedEvaluator(RuleEvaluator):
    """Evaluate industry is not in excluded list"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        excluded_industries = rule.value_list or []
        actual_industry = context.industry or ""
        
        # Case-insensitive comparison
        excluded_industries_lower = [i.lower() for i in excluded_industries]
        passed = actual_industry.lower() not in excluded_industries_lower
        
        if passed:
            message = f"PASS: Industry '{actual_industry}' is not excluded"
        else:
            message = f"FAIL: Industry '{actual_industry}' is excluded"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class NoBankruptcyEvaluator(RuleEvaluator):
    """Evaluate no bankruptcy flag"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        has_bankruptcy = context.guarantor_bankruptcy
        passed = not has_bankruptcy
        
        if passed:
            message = "PASS: No bankruptcy on record"
        else:
            message = "FAIL: Bankruptcy on record (not allowed)"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class NoChargeoffEvaluator(RuleEvaluator):
    """Evaluate no chargeoff flag"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        has_chargeoff = context.guarantor_chargeoff
        passed = not has_chargeoff
        
        if passed:
            message = "PASS: No charge-offs on record"
        else:
            message = "FAIL: Charge-off on record (not allowed)"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class MaxDelinquenciesEvaluator(RuleEvaluator):
    """Evaluate maximum delinquencies allowed"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        max_delinquencies = int(rule.value_numeric)
        actual_delinquencies = context.guarantor_delinquencies
        
        passed = actual_delinquencies <= max_delinquencies
        
        if passed:
            message = f"PASS: {actual_delinquencies} delinquencies within maximum of {max_delinquencies}"
        else:
            message = f"FAIL: {actual_delinquencies} delinquencies exceeds maximum of {max_delinquencies}"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class HomeownershipRequiredEvaluator(RuleEvaluator):
    """Evaluate homeownership requirement"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        homeownership = context.guarantor_homeownership
        
        if not homeownership:
            return RuleResult(
                passed=False,
                message="FAIL: Homeownership status not provided (required)",
                weight=rule.weight,
                severity=rule.severity,
                rule_type=rule.rule_type
            )
        
        passed = homeownership.lower() == "own"
        
        if passed:
            message = "PASS: Homeownership requirement met"
        else:
            message = f"FAIL: Homeownership required (current status: {homeownership})"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class MinTradelinesEvaluator(RuleEvaluator):
    """Evaluate minimum tradelines requirement"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        min_tradelines = int(rule.value_numeric)
        actual_tradelines = context.tradeline_count
        
        passed = actual_tradelines >= min_tradelines
        
        if passed:
            message = f"PASS: {actual_tradelines} tradelines meets minimum of {min_tradelines}"
        else:
            message = f"FAIL: {actual_tradelines} tradelines below minimum of {min_tradelines}"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class MaxLTVEvaluator(RuleEvaluator):
    """Evaluate maximum LTV ratio"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        max_ltv = rule.value_numeric
        actual_ltv = context.ltv_ratio
        
        passed = actual_ltv <= max_ltv
        
        if passed:
            message = f"PASS: LTV ratio {actual_ltv:.1f}% within maximum of {max_ltv:.1f}%"
        else:
            message = f"FAIL: LTV ratio {actual_ltv:.1f}% exceeds maximum of {max_ltv:.1f}%"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


class MinDownPaymentEvaluator(RuleEvaluator):
    """Evaluate minimum down payment percentage"""
    
    def evaluate(self, rule: PolicyRule, context: ApplicationContext) -> RuleResult:
        min_down_pct = rule.value_numeric
        # Calculate down payment from LTV
        actual_down_pct = 100 - context.ltv_ratio if context.ltv_ratio > 0 else 0
        
        passed = actual_down_pct >= min_down_pct
        
        if passed:
            message = f"PASS: Down payment {actual_down_pct:.1f}% meets minimum of {min_down_pct:.1f}%"
        else:
            message = f"FAIL: Down payment {actual_down_pct:.1f}% below minimum of {min_down_pct:.1f}%"
        
        return RuleResult(
            passed=passed,
            message=message,
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )


# Evaluator registry
EVALUATOR_REGISTRY: Dict[RuleType, RuleEvaluator] = {
    RuleType.MIN_FICO: MinFicoEvaluator(),
    RuleType.MIN_PAYNET: MinPaynetEvaluator(),
    RuleType.MIN_TRANSUNION: MinTransunionEvaluator(),
    RuleType.MIN_YEARS_IN_BUSINESS: MinYearsInBusinessEvaluator(),
    RuleType.MIN_REVENUE: MinRevenueEvaluator(),
    RuleType.LOAN_AMOUNT_RANGE: LoanAmountRangeEvaluator(),
    RuleType.TERM_RANGE: TermRangeEvaluator(),
    RuleType.EQUIPMENT_TYPE_ALLOWED: EquipmentTypeEvaluator(),
    RuleType.EQUIPMENT_AGE_MAX: EquipmentAgeMaxEvaluator(),
    RuleType.STATE_ALLOWED: StateAllowedEvaluator(),
    RuleType.STATE_EXCLUDED: StateExcludedEvaluator(),
    RuleType.INDUSTRY_EXCLUDED: IndustryExcludedEvaluator(),
    RuleType.NO_BANKRUPTCY: NoBankruptcyEvaluator(),
    RuleType.NO_CHARGEOFF: NoChargeoffEvaluator(),
    RuleType.MAX_DELINQUENCIES: MaxDelinquenciesEvaluator(),
    RuleType.HOMEOWNERSHIP_REQUIRED: HomeownershipRequiredEvaluator(),
    RuleType.MIN_TRADELINES: MinTradelinesEvaluator(),
    RuleType.MAX_LTV: MaxLTVEvaluator(),
    RuleType.MIN_DOWN_PAYMENT: MinDownPaymentEvaluator(),
}


def evaluate_rule(rule: PolicyRule, context: ApplicationContext) -> RuleResult:
    """Evaluate a single rule against application context"""
    evaluator = EVALUATOR_REGISTRY.get(rule.rule_type)
    
    if not evaluator:
        return RuleResult(
            passed=False,
            message=f"Unknown rule type: {rule.rule_type}",
            weight=rule.weight,
            severity=rule.severity,
            rule_type=rule.rule_type
        )
    
    return evaluator.evaluate(rule, context)
