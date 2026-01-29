from __future__ import annotations
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict
from datetime import datetime


# Match Run Schemas
class MatchRunBase(BaseModel):
    status: str = "pending"


class MatchRun(MatchRunBase):
    id: int
    loan_request_id: int
    started_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    attempt_count: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# Match Result Schemas
class MatchResultBase(BaseModel):
    is_eligible: bool
    fit_score: float = Field(..., ge=0, le=100)
    reasons_met: List[Dict] = []
    reasons_failed: List[Dict] = []


class MatchResult(MatchResultBase):
    id: int
    match_run_id: int
    lender_id: int
    program_id: Optional[int] = None
    evaluated_at: datetime
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# Match Result with Lender Info
class MatchResultWithLender(MatchResult):
    lender_name: str
    program_name: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


# Underwriting Request
class UnderwritingRequest(BaseModel):
    loan_request_id: int


# Underwriting Response
class UnderwritingResponse(BaseModel):
    match_run_id: int
    status: str
    message: str
