from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.business import Business
from app.models.guarantor import PersonalGuarantor
from app.models.credit import BusinessCredit
from app.models.loan import LoanRequest
from app.schemas.application import (
    ApplicationCreate,
    ApplicationDetail,
    LoanRequest as LoanRequestSchema,
    LoanRequestCreate,
    LoanRequestUpdate,
)

router = APIRouter(prefix="/applications", tags=["applications"])


@router.post("", response_model=LoanRequestSchema, status_code=status.HTTP_201_CREATED)
def create_application(
    application: ApplicationCreate,
    db: Session = Depends(get_db)
):
    """Create a new loan application with all related data"""
    try:
        # Create business
        business = Business(**application.business.model_dump())
        db.add(business)
        db.flush()
        
        # Create guarantors
        for guarantor_data in application.guarantors:
            guarantor = PersonalGuarantor(
                **guarantor_data.model_dump(),
                business_id=business.id
            )
            db.add(guarantor)
        
        # Create business credit
        credit = BusinessCredit(
            **application.business_credit.model_dump(),
            business_id=business.id
        )
        db.add(credit)
        
        # Create loan request
        loan_request = LoanRequest(
            **application.loan_request.model_dump(),
            business_id=business.id,
            status="draft"
        )
        db.add(loan_request)
        
        db.commit()
        db.refresh(loan_request)
        
        return loan_request
        
    except Exception as e:
        db.rollback()
        print(f"DEBUG: Application creation error: {str(e)}") # Log the error to terminal
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to create application: {str(e)}"
        )


@router.get("", response_model=List[LoanRequestSchema])
def list_applications(
    skip: int = 0,
    limit: int = 100,
    status_filter: str = None,
    search: str = None,
    db: Session = Depends(get_db)
):
    """List all loan applications"""
    query = db.query(LoanRequest).join(Business)
    
    if status_filter:
        query = query.filter(LoanRequest.status == status_filter)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (Business.name.ilike(search_term)) | 
            (LoanRequest.equipment_type.ilike(search_term))
        )
    
    # Sort by creation date descending
    query = query.order_by(LoanRequest.created_at.desc())
    
    applications = query.offset(skip).limit(limit).all()
    return applications


@router.get("/{application_id}", response_model=ApplicationDetail)
def get_application(
    application_id: int,
    db: Session = Depends(get_db)
):
    """Get application details with all related data"""
    loan_request = db.query(LoanRequest).filter(LoanRequest.id == application_id).first()
    
    if not loan_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application {application_id} not found"
        )
    
    return {
        "business": loan_request.business,
        "guarantors": loan_request.business.guarantors,
        "business_credit": loan_request.business.credit,
        "loan_request": loan_request
    }


@router.put("/{application_id}", response_model=LoanRequestSchema)
def update_application(
    application_id: int,
    update_data: LoanRequestUpdate,
    db: Session = Depends(get_db)
):
    """Update a loan application"""
    loan_request = db.query(LoanRequest).filter(LoanRequest.id == application_id).first()
    
    if not loan_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application {application_id} not found"
        )
    
    # Update fields
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(loan_request, field, value)
    
    db.commit()
    db.refresh(loan_request)
    
    return loan_request


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    application_id: int,
    db: Session = Depends(get_db)
):
    """Delete a loan application"""
    loan_request = db.query(LoanRequest).filter(LoanRequest.id == application_id).first()
    
    if not loan_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application {application_id} not found"
        )
    
    # Delete business (cascades to all related data)
    db.delete(loan_request.business)
    db.commit()
    
    return None
