from __future__ import annotations
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
from app.models.loan import LoanRequest
from app.models.match import MatchRun
from app.models.result import MatchResult
from app.services.matching_service import MatchingService


class UnderwritingService:
    """Service for orchestrating the underwriting workflow"""
    
    def __init__(self, db: Session):
        self.db = db
        self.matching_service = MatchingService(db)
    
    def validate_application(self, loan_request: LoanRequest) -> tuple[bool, Optional[str]]:
        """Validate that application is complete"""
        errors = []
        
        # Check business data
        if not loan_request.business:
            errors.append("Business information is missing")
        else:
            if not loan_request.business.name:
                errors.append("Business name is required")
            if not loan_request.business.state:
                errors.append("Business state is required")
            if loan_request.business.years_in_business is None:
                errors.append("Years in business is required")
            if loan_request.business.annual_revenue is None:
                errors.append("Annual revenue is required")
        
        # Check guarantor data
        if not loan_request.business or not loan_request.business.guarantors:
            errors.append("At least one personal guarantor is required")
        
        # Check loan request data
        if not loan_request.amount or loan_request.amount <= 0:
            errors.append("Loan amount must be greater than 0")
        if not loan_request.term_months or loan_request.term_months <= 0:
            errors.append("Loan term must be greater than 0")
        if not loan_request.equipment_type:
            errors.append("Equipment type is required")
        
        if errors:
            return False, "; ".join(errors)
        
        return True, None
    
    def start_underwriting(self, loan_request_id: int) -> MatchRun:
        """Start underwriting workflow for a loan request"""
        # Get loan request with all related data
        loan_request = self.db.query(LoanRequest).filter(
            LoanRequest.id == loan_request_id
        ).first()
        
        if not loan_request:
            raise ValueError(f"Loan request {loan_request_id} not found")
        
        # Validate application
        is_valid, error_message = self.validate_application(loan_request)
        if not is_valid:
            # Create failed match run
            match_run = MatchRun(
                loan_request_id=loan_request_id,
                status="failed",
                started_at=datetime.utcnow(),
                completed_at=datetime.utcnow(),
                error_message=f"Validation failed: {error_message}"
            )
            self.db.add(match_run)
            self.db.commit()
            return match_run
        
        # Create match run
        match_run = MatchRun(
            loan_request_id=loan_request_id,
            status="running",
            started_at=datetime.utcnow()
        )
        self.db.add(match_run)
        self.db.commit()
        self.db.refresh(match_run)
        
        try:
            # Execute matching
            matches = self.matching_service.match_all_lenders(loan_request)
            
            # Persist results
            for match in matches:
                result = MatchResult(
                    match_run_id=match_run.id,
                    lender_id=match.lender.id,
                    program_id=match.best_program.id if match.best_program else None,
                    is_eligible=match.is_eligible,
                    fit_score=match.fit_score,
                    reasons_met=match.reasons_met,
                    reasons_failed=match.reasons_failed,
                    evaluated_at=datetime.utcnow()
                )
                self.db.add(result)
            
            # Update match run status
            match_run.status = "completed"
            match_run.completed_at = datetime.utcnow()
            
            # Update loan request status
            loan_request.status = "matched"
            
            self.db.commit()
            self.db.refresh(match_run)
            
        except Exception as e:
            # Handle errors
            match_run.status = "failed"
            match_run.completed_at = datetime.utcnow()
            match_run.error_message = str(e)
            self.db.commit()
            self.db.refresh(match_run)
            
            # Re-raise for logging
            raise
        
        return match_run
    
    def get_match_run_status(self, match_run_id: int) -> Optional[MatchRun]:
        """Get status of a match run"""
        return self.db.query(MatchRun).filter(MatchRun.id == match_run_id).first()
    
    def get_match_results(self, match_run_id: int) -> List[MatchResult]:
        """Get all match results for a run"""
        return self.db.query(MatchResult).filter(
            MatchResult.match_run_id == match_run_id
        ).order_by(MatchResult.fit_score.desc()).all()
