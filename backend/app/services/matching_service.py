from __future__ import annotations
from typing import List, Dict, Tuple
from sqlalchemy.orm import Session
from app.models.lender import Lender
from app.models.program import LenderProgram
from app.models.rule import PolicyRule, RuleSeverity
from app.models.loan import LoanRequest
from app.models.business import Business
from app.models.guarantor import PersonalGuarantor
from app.models.credit import BusinessCredit
from app.services.rule_engine import ApplicationContext, RuleResult, evaluate_rule


class ProgramEvaluation:
    """Result of evaluating a program"""
    def __init__(self, program: LenderProgram):
        self.program = program
        self.is_eligible = True
        self.fit_score = 0.0
        self.reasons_met: List[Dict] = []
        self.reasons_failed: List[Dict] = []
        self.rule_results: List[RuleResult] = []


class LenderMatch:
    """Result of matching a lender"""
    def __init__(self, lender: Lender):
        self.lender = lender
        self.best_program: LenderProgram = None
        self.is_eligible = False
        self.fit_score = 0.0
        self.reasons_met: List[Dict] = []
        self.reasons_failed: List[Dict] = []


class MatchingService:
    """Service for matching loan applications to lenders"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def build_application_context(self, loan_request: LoanRequest) -> ApplicationContext:
        """Build application context from loan request and related data"""
        business = loan_request.business
        credit = business.credit
        
        # Get primary guarantor (first one or highest ownership)
        guarantor = None
        if business.guarantors:
            guarantor = max(business.guarantors, key=lambda g: g.ownership_percentage or 0)
        
        return ApplicationContext(
            # Business
            business_name=business.name,
            industry=business.industry,
            state=business.state,
            years_in_business=business.years_in_business,
            annual_revenue=business.annual_revenue,
            entity_type=business.entity_type,
            
            # Personal Guarantor
            guarantor_fico=guarantor.fico_score if guarantor else None,
            guarantor_bankruptcy=guarantor.bankruptcy_flag if guarantor else False,
            guarantor_chargeoff=guarantor.chargeoff_flag if guarantor else False,
            guarantor_delinquencies=guarantor.delinquency_count if guarantor else 0,
            guarantor_homeownership=guarantor.homeownership_status if guarantor else None,
            guarantor_years_at_residence=guarantor.years_at_residence if guarantor else None,
            
            # Business Credit
            paynet_score=credit.paynet_score if credit else None,
            transunion_score=credit.transunion_score if credit else None,
            tradeline_count=credit.tradeline_count if credit else 0,
            business_derogatory_count=credit.derogatory_count if credit else 0,
            
            # Loan Request
            loan_amount=loan_request.amount,
            term_months=loan_request.term_months,
            equipment_type=loan_request.equipment_type,
            equipment_year=loan_request.equipment_year,
            equipment_age=loan_request.equipment_age,
            equipment_cost=loan_request.equipment_cost,
            equipment_condition=loan_request.equipment_condition,
            ltv_ratio=loan_request.ltv_ratio,
        )
    
    def evaluate_program(
        self, 
        program: LenderProgram, 
        context: ApplicationContext
    ) -> ProgramEvaluation:
        """Evaluate a single program against application context"""
        evaluation = ProgramEvaluation(program)
        
        # Get all active rules for this program
        active_rules = [r for r in program.rules if r.is_active]
        
        # Evaluate each rule
        for rule in active_rules:
            result = evaluate_rule(rule, context)
            evaluation.rule_results.append(result)
            
            if result.passed:
                evaluation.reasons_met.append({
                    "rule_type": result.rule_type.value,
                    "message": result.message,
                    "severity": result.severity.value
                })
            else:
                evaluation.reasons_failed.append({
                    "rule_type": result.rule_type.value,
                    "message": result.message,
                    "severity": result.severity.value
                })
                
                # If a REQUIRED rule fails, mark as ineligible
                if result.severity == RuleSeverity.REQUIRED:
                    evaluation.is_eligible = False
        
        # Calculate fit score
        evaluation.fit_score = self.calculate_fit_score(evaluation.rule_results)
        
        return evaluation
    
    def calculate_fit_score(self, rule_results: List[RuleResult]) -> float:
        """
        Calculate fit score (0-100) based on rule results
        
        Algorithm:
        - Required rules passed: 60% weight
        - Preferred rules passed: 20% weight
        - Margin above minimums: 20% weight
        """
        if not rule_results:
            return 0.0
        
        required_rules = [r for r in rule_results if r.severity == RuleSeverity.REQUIRED]
        preferred_rules = [r for r in rule_results if r.severity == RuleSeverity.PREFERRED]
        
        # Required rules score (60%)
        required_score = 0.0
        if required_rules:
            required_passed = sum(1 for r in required_rules if r.passed)
            required_score = (required_passed / len(required_rules)) * 60.0
        
        # Preferred rules score (20%)
        preferred_score = 0.0
        if preferred_rules:
            preferred_passed = sum(1 for r in preferred_rules if r.passed)
            preferred_score = (preferred_passed / len(preferred_rules)) * 20.0
        
        # Weighted pass rate (20%)
        total_weight = sum(r.weight for r in rule_results)
        if total_weight > 0:
            weighted_passed = sum(r.weight for r in rule_results if r.passed)
            weighted_score = (weighted_passed / total_weight) * 20.0
        else:
            weighted_score = 0.0
        
        final_score = required_score + preferred_score + weighted_score
        
        return round(min(100.0, max(0.0, final_score)), 1)
    
    def match_lender(self, lender: Lender, context: ApplicationContext) -> LenderMatch:
        """Match a lender by evaluating all its programs"""
        match = LenderMatch(lender)
        
        # Get all active programs for this lender, sorted by tier
        active_programs = sorted(
            [p for p in lender.programs if p.is_active],
            key=lambda p: p.tier_level
        )
        
        best_evaluation = None
        
        # Evaluate each program
        for program in active_programs:
            evaluation = self.evaluate_program(program, context)
            
            # If eligible and better than current best, update
            if evaluation.is_eligible:
                if best_evaluation is None or evaluation.fit_score > best_evaluation.fit_score:
                    best_evaluation = evaluation
        
        # If we found an eligible program, use it
        if best_evaluation:
            match.best_program = best_evaluation.program
            match.is_eligible = True
            match.fit_score = best_evaluation.fit_score
            match.reasons_met = best_evaluation.reasons_met
            match.reasons_failed = best_evaluation.reasons_failed
        else:
            # Not eligible - use first program's evaluation for reasons
            if active_programs:
                first_evaluation = self.evaluate_program(active_programs[0], context)
                match.is_eligible = False
                match.fit_score = 0.0
                match.reasons_met = first_evaluation.reasons_met
                match.reasons_failed = first_evaluation.reasons_failed
        
        return match
    
    def match_all_lenders(self, loan_request: LoanRequest) -> List[LenderMatch]:
        """Match loan request against all active lenders"""
        # Build application context
        context = self.build_application_context(loan_request)
        
        # Get all active lenders
        lenders = self.db.query(Lender).filter(Lender.is_active == True).all()
        
        # Match each lender
        matches = []
        for lender in lenders:
            match = self.match_lender(lender, context)
            matches.append(match)
        
        # Sort by fit score (descending)
        matches.sort(key=lambda m: m.fit_score, reverse=True)
        
        return matches
