from __future__ import annotations
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from app.models.rule import RuleType, RuleSeverity


# Lender Schemas
class LenderBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    contact_info: Optional[str] = None
    is_active: bool = True


class LenderCreate(LenderBase):
    pass


class LenderUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    contact_info: Optional[str] = None
    is_active: Optional[bool] = None


class Lender(LenderBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# Lender Program Schemas
class LenderProgramBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    tier_level: int = Field(1, ge=1)
    description: Optional[str] = None
    min_amount: Optional[float] = Field(None, ge=0)
    max_amount: Optional[float] = Field(None, ge=0)
    is_active: bool = True


class LenderProgramCreate(LenderProgramBase):
    lender_id: int


class LenderProgramUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    tier_level: Optional[int] = Field(None, ge=1)
    description: Optional[str] = None
    min_amount: Optional[float] = Field(None, ge=0)
    max_amount: Optional[float] = Field(None, ge=0)
    is_active: Optional[bool] = None


class LenderProgram(LenderProgramBase):
    id: int
    lender_id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# Policy Rule Schemas
class PolicyRuleBase(BaseModel):
    rule_type: RuleType
    severity: RuleSeverity = RuleSeverity.REQUIRED
    value_numeric: Optional[float] = None
    value_text: Optional[str] = Field(None, max_length=255)
    value_list: Optional[list] = None
    operator: Optional[str] = Field(None, max_length=20)
    message_template: str = Field(..., min_length=1)
    weight: float = Field(1.0, ge=0)
    is_active: bool = True


class PolicyRuleCreate(PolicyRuleBase):
    program_id: int


class PolicyRuleUpdate(BaseModel):
    rule_type: Optional[RuleType] = None
    severity: Optional[RuleSeverity] = None
    value_numeric: Optional[float] = None
    value_text: Optional[str] = Field(None, max_length=255)
    value_list: Optional[list] = None
    operator: Optional[str] = Field(None, max_length=20)
    message_template: Optional[str] = Field(None, min_length=1)
    weight: Optional[float] = Field(None, ge=0)
    is_active: Optional[bool] = None


class PolicyRule(PolicyRuleBase):
    id: int
    program_id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# Lender with Programs
class LenderWithPrograms(Lender):
    programs: List[LenderProgram] = []
    
    model_config = ConfigDict(from_attributes=True)


# Program with Rules
class ProgramWithRules(LenderProgram):
    rules: List[PolicyRule] = []
    
    model_config = ConfigDict(from_attributes=True)
