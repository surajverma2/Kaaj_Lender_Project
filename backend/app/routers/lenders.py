from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.lender import Lender
from app.models.program import LenderProgram
from app.models.rule import PolicyRule
from app.schemas.lender import (
    Lender as LenderSchema,
    LenderCreate,
    LenderUpdate,
    LenderWithPrograms,
    LenderProgram as LenderProgramSchema,
    LenderProgramCreate,
    LenderProgramUpdate,
    ProgramWithRules,
    PolicyRule as PolicyRuleSchema,
    PolicyRuleCreate,
    PolicyRuleUpdate,
)

router = APIRouter(prefix="/lenders", tags=["lenders"])


# Lender endpoints
@router.post("", response_model=LenderSchema, status_code=status.HTTP_201_CREATED)
def create_lender(
    lender: LenderCreate,
    db: Session = Depends(get_db)
):
    """Create a new lender"""
    db_lender = Lender(**lender.model_dump())
    db.add(db_lender)
    db.commit()
    db.refresh(db_lender)
    return db_lender


@router.get("", response_model=List[LenderSchema])
def list_lenders(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    """List all lenders"""
    query = db.query(Lender)
    
    if active_only:
        query = query.filter(Lender.is_active == True)
    
    lenders = query.offset(skip).limit(limit).all()
    return lenders


@router.get("/{lender_id}", response_model=LenderWithPrograms)
def get_lender(
    lender_id: int,
    db: Session = Depends(get_db)
):
    """Get lender details with programs"""
    lender = db.query(Lender).filter(Lender.id == lender_id).first()
    
    if not lender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Lender {lender_id} not found"
        )
    
    return lender


@router.put("/{lender_id}", response_model=LenderSchema)
def update_lender(
    lender_id: int,
    update_data: LenderUpdate,
    db: Session = Depends(get_db)
):
    """Update a lender"""
    lender = db.query(Lender).filter(Lender.id == lender_id).first()
    
    if not lender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Lender {lender_id} not found"
        )
    
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(lender, field, value)
    
    db.commit()
    db.refresh(lender)
    
    return lender


@router.delete("/{lender_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lender(
    lender_id: int,
    db: Session = Depends(get_db)
):
    """Soft delete a lender"""
    lender = db.query(Lender).filter(Lender.id == lender_id).first()
    
    if not lender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Lender {lender_id} not found"
        )
    
    lender.is_active = False
    db.commit()
    
    return None


# Program endpoints
@router.post("/{lender_id}/programs", response_model=LenderProgramSchema, status_code=status.HTTP_201_CREATED)
def create_program(
    lender_id: int,
    program: LenderProgramCreate,
    db: Session = Depends(get_db)
):
    """Create a new program for a lender"""
    # Verify lender exists
    lender = db.query(Lender).filter(Lender.id == lender_id).first()
    if not lender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Lender {lender_id} not found"
        )
    
    db_program = LenderProgram(**program.model_dump())
    db.add(db_program)
    db.commit()
    db.refresh(db_program)
    return db_program


@router.get("/{lender_id}/programs", response_model=List[LenderProgramSchema])
def list_programs(
    lender_id: int,
    db: Session = Depends(get_db)
):
    """List all programs for a lender"""
    programs = db.query(LenderProgram).filter(
        LenderProgram.lender_id == lender_id
    ).all()
    return programs


@router.get("/programs/{program_id}", response_model=ProgramWithRules)
def get_program(
    program_id: int,
    db: Session = Depends(get_db)
):
    """Get program details with rules"""
    program = db.query(LenderProgram).filter(LenderProgram.id == program_id).first()
    
    if not program:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Program {program_id} not found"
        )
    
    return program


@router.put("/programs/{program_id}", response_model=LenderProgramSchema)
def update_program(
    program_id: int,
    update_data: LenderProgramUpdate,
    db: Session = Depends(get_db)
):
    """Update a program"""
    program = db.query(LenderProgram).filter(LenderProgram.id == program_id).first()
    
    if not program:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Program {program_id} not found"
        )
    
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(program, field, value)
    
    db.commit()
    db.refresh(program)
    
    return program


@router.delete("/programs/{program_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_program(
    program_id: int,
    db: Session = Depends(get_db)
):
    """Delete a program and its rules (rules handled by CASCADE)"""
    program = db.query(LenderProgram).filter(LenderProgram.id == program_id).first()
    
    if not program:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Program {program_id} not found"
        )
    
    db.delete(program)
    db.commit()
    
    return None


# Rule endpoints
@router.post("/programs/{program_id}/rules", response_model=PolicyRuleSchema, status_code=status.HTTP_201_CREATED)
def create_rule(
    program_id: int,
    rule: PolicyRuleCreate,
    db: Session = Depends(get_db)
):
    """Create a new rule for a program"""
    # Verify program exists
    program = db.query(LenderProgram).filter(LenderProgram.id == program_id).first()
    if not program:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Program {program_id} not found"
        )
    
    db_rule = PolicyRule(**rule.model_dump())
    db.add(db_rule)
    db.commit()
    db.refresh(db_rule)
    return db_rule


@router.get("/programs/{program_id}/rules", response_model=List[PolicyRuleSchema])
def list_rules(
    program_id: int,
    db: Session = Depends(get_db)
):
    """List all rules for a program"""
    rules = db.query(PolicyRule).filter(
        PolicyRule.program_id == program_id
    ).all()
    return rules


@router.put("/rules/{rule_id}", response_model=PolicyRuleSchema)
def update_rule(
    rule_id: int,
    update_data: PolicyRuleUpdate,
    db: Session = Depends(get_db)
):
    """Update a rule"""
    rule = db.query(PolicyRule).filter(PolicyRule.id == rule_id).first()
    
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Rule {rule_id} not found"
        )
    
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(rule, field, value)
    
    db.commit()
    db.refresh(rule)
    
    return rule


@router.delete("/rules/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rule(
    rule_id: int,
    db: Session = Depends(get_db)
):
    """Delete a rule"""
    rule = db.query(PolicyRule).filter(PolicyRule.id == rule_id).first()
    
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Rule {rule_id} not found"
        )
    
    db.delete(rule)
    db.commit()
    
    return None
