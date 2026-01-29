from __future__ import annotations
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime


# Business Schemas
class BusinessBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    industry: Optional[str] = Field(None, max_length=100)
    state: str = Field(..., min_length=2, max_length=2)
    years_in_business: float = Field(..., ge=0)
    annual_revenue: float = Field(..., ge=0)
    entity_type: Optional[str] = Field(None, max_length=50)


class BusinessCreate(BusinessBase):
    pass


class BusinessUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    industry: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, min_length=2, max_length=2)
    years_in_business: Optional[float] = Field(None, ge=0)
    annual_revenue: Optional[float] = Field(None, ge=0)
    entity_type: Optional[str] = Field(None, max_length=50)


class Business(BusinessBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# Personal Guarantor Schemas
class PersonalGuarantorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    ownership_percentage: Optional[float] = Field(None, ge=0, le=100)
    fico_score: Optional[int] = Field(None, ge=300, le=850)
    bankruptcy_flag: bool = False
    chargeoff_flag: bool = False
    delinquency_count: int = Field(0, ge=0)
    years_at_residence: Optional[float] = Field(None, ge=0)
    homeownership_status: Optional[str] = Field(None, max_length=20)


class PersonalGuarantorCreate(PersonalGuarantorBase):
    business_id: int


class PersonalGuarantorUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    ownership_percentage: Optional[float] = Field(None, ge=0, le=100)
    fico_score: Optional[int] = Field(None, ge=300, le=850)
    bankruptcy_flag: Optional[bool] = None
    chargeoff_flag: Optional[bool] = None
    delinquency_count: Optional[int] = Field(None, ge=0)
    years_at_residence: Optional[float] = Field(None, ge=0)
    homeownership_status: Optional[str] = Field(None, max_length=20)


class PersonalGuarantor(PersonalGuarantorBase):
    id: int
    business_id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# Business Credit Schemas
class BusinessCreditBase(BaseModel):
    paynet_score: Optional[int] = Field(None, ge=0, le=1000)
    transunion_score: Optional[int] = Field(None, ge=0, le=1000)
    tradeline_count: int = Field(0, ge=0)
    derogatory_count: int = Field(0, ge=0)


class BusinessCreditCreate(BusinessCreditBase):
    business_id: int


class BusinessCreditUpdate(BaseModel):
    paynet_score: Optional[int] = Field(None, ge=0, le=1000)
    transunion_score: Optional[int] = Field(None, ge=0, le=1000)
    tradeline_count: Optional[int] = Field(None, ge=0)
    derogatory_count: Optional[int] = Field(None, ge=0)


class BusinessCredit(BusinessCreditBase):
    id: int
    business_id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# Loan Request Schemas
class LoanRequestBase(BaseModel):
    amount: float = Field(..., gt=0)
    term_months: int = Field(..., gt=0, le=360)
    equipment_type: str = Field(..., min_length=1, max_length=100)
    equipment_year: Optional[int] = Field(None, ge=1900, le=2100)
    equipment_cost: Optional[float] = Field(None, ge=0)
    equipment_condition: Optional[str] = Field(None, max_length=20)
    use_case: Optional[str] = Field(None, max_length=255)


class LoanRequestCreate(LoanRequestBase):
    business_id: int


class LoanRequestUpdate(BaseModel):
    amount: Optional[float] = Field(None, gt=0)
    term_months: Optional[int] = Field(None, gt=0, le=360)
    equipment_type: Optional[str] = Field(None, min_length=1, max_length=100)
    equipment_year: Optional[int] = Field(None, ge=1900, le=2100)
    equipment_cost: Optional[float] = Field(None, ge=0)
    equipment_condition: Optional[str] = Field(None, max_length=20)
    use_case: Optional[str] = Field(None, max_length=255)
    status: Optional[str] = Field(None, max_length=20)


class LoanRequest(LoanRequestBase):
    id: int
    business_id: int
    status: str
    created_at: datetime
    updated_at: datetime
    
    # Computed properties
    equipment_age: int
    ltv_ratio: float
    
    model_config = ConfigDict(from_attributes=True)


# Complete Application Schema (for creation)
class ApplicationCreate(BaseModel):
    """Complete application with all related data"""
    # Business
    business: BusinessCreate
    
    # Guarantors (at least one)
    guarantors: List[PersonalGuarantorBase] = Field(..., min_length=1)
    
    # Business credit
    business_credit: BusinessCreditBase
    
    # Loan request
    loan_request: LoanRequestBase


class ApplicationDetail(BaseModel):
    """Complete application details"""
    business: Business
    guarantors: List[PersonalGuarantor]
    business_credit: Optional[BusinessCredit]
    loan_request: LoanRequest
    
    model_config = ConfigDict(from_attributes=True)
