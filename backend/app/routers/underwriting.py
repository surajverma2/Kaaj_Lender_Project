from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.match import MatchRun
from app.models.result import MatchResult
from app.models.lender import Lender
from app.models.program import LenderProgram
from app.schemas.matching import (
    UnderwritingRequest,
    UnderwritingResponse,
    MatchRun as MatchRunSchema,
    MatchResultWithLender,
)
from app.services.underwriting_service import UnderwritingService

router = APIRouter(prefix="/underwriting", tags=["underwriting"])


def run_underwriting_background(loan_request_id: int, db: Session):
    """Background task to run underwriting"""
    try:
        service = UnderwritingService(db)
        service.start_underwriting(loan_request_id)
    except Exception as e:
        print(f"Underwriting failed: {str(e)}")
    finally:
        db.close()


@router.post("/start", response_model=UnderwritingResponse)
def start_underwriting(
    request: UnderwritingRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Start underwriting workflow for a loan application"""
    try:
        service = UnderwritingService(db)
        match_run = service.start_underwriting(request.loan_request_id)
        
        return UnderwritingResponse(
            match_run_id=match_run.id,
            status=match_run.status,
            message=f"Underwriting {'completed' if match_run.status == 'completed' else 'started'} successfully"
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Underwriting failed: {str(e)}"
        )


@router.get("/runs/{run_id}", response_model=MatchRunSchema)
def get_match_run_status(
    run_id: int,
    db: Session = Depends(get_db)
):
    """Get status of an underwriting run"""
    match_run = db.query(MatchRun).filter(MatchRun.id == run_id).first()
    
    if not match_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Match run {run_id} not found"
        )
    
    return match_run


@router.get("/runs/{run_id}/results", response_model=List[MatchResultWithLender])
def get_match_results(
    run_id: int,
    db: Session = Depends(get_db)
):
    """Get detailed match results for an underwriting run"""
    match_run = db.query(MatchRun).filter(MatchRun.id == run_id).first()
    
    if not match_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Match run {run_id} not found"
        )
    
    # Get results with lender and program info
    results = db.query(MatchResult).filter(
        MatchResult.match_run_id == run_id
    ).order_by(MatchResult.fit_score.desc()).all()
    
    # Enrich with lender/program names
    enriched_results = []
    for result in results:
        lender = db.query(Lender).filter(Lender.id == result.lender_id).first()
        program = None
        if result.program_id:
            program = db.query(LenderProgram).filter(LenderProgram.id == result.program_id).first()
        
        enriched_results.append({
            **result.__dict__,
            "lender_name": lender.name if lender else "Unknown",
            "program_name": program.name if program else None
        })
    
    return enriched_results


@router.get("/applications/{application_id}/latest", response_model=MatchRunSchema)
def get_latest_match_run(
    application_id: int,
    db: Session = Depends(get_db)
):
    """Get the latest match run for an application"""
    match_run = db.query(MatchRun).filter(
        MatchRun.loan_request_id == application_id
    ).order_by(MatchRun.created_at.desc()).first()
    
    if not match_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No match runs found for application {application_id}"
        )
    
    return match_run
