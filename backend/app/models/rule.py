from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy.orm import relationship
from app.db.base import Base, TimestampMixin
import enum


class RuleType(str, enum.Enum):
    """Enumeration of rule types"""
    MIN_FICO = "MIN_FICO"
    MIN_PAYNET = "MIN_PAYNET"
    MIN_TRANSUNION = "MIN_TRANSUNION"
    MIN_YEARS_IN_BUSINESS = "MIN_YEARS_IN_BUSINESS"
    MIN_REVENUE = "MIN_REVENUE"
    LOAN_AMOUNT_RANGE = "LOAN_AMOUNT_RANGE"
    TERM_RANGE = "TERM_RANGE"
    EQUIPMENT_TYPE_ALLOWED = "EQUIPMENT_TYPE_ALLOWED"
    EQUIPMENT_AGE_MAX = "EQUIPMENT_AGE_MAX"
    STATE_ALLOWED = "STATE_ALLOWED"
    STATE_EXCLUDED = "STATE_EXCLUDED"
    INDUSTRY_EXCLUDED = "INDUSTRY_EXCLUDED"
    NO_BANKRUPTCY = "NO_BANKRUPTCY"
    NO_CHARGEOFF = "NO_CHARGEOFF"
    MAX_DELINQUENCIES = "MAX_DELINQUENCIES"
    HOMEOWNERSHIP_REQUIRED = "HOMEOWNERSHIP_REQUIRED"
    MIN_TRADELINES = "MIN_TRADELINES"
    MAX_LTV = "MAX_LTV"
    MIN_DOWN_PAYMENT = "MIN_DOWN_PAYMENT"


class RuleSeverity(str, enum.Enum):
    """Rule severity levels"""
    REQUIRED = "REQUIRED"  # Must pass for eligibility
    PREFERRED = "PREFERRED"  # Affects fit score but not eligibility


class PolicyRule(Base, TimestampMixin):
    """Extensible policy rule"""
    __tablename__ = "policy_rules"
    
    id = Column(Integer, primary_key=True, index=True)
    program_id = Column(Integer, ForeignKey("lender_programs.id", ondelete="CASCADE"), nullable=False)
    
    rule_type = Column(SQLEnum(RuleType), nullable=False)
    severity = Column(SQLEnum(RuleSeverity), default=RuleSeverity.REQUIRED)
    
    # Flexible value storage
    value_numeric = Column(Float)  # For numeric comparisons
    value_text = Column(String(255))  # For text comparisons
    value_list = Column(JSON)  # For lists (states, equipment types, etc.)
    
    # Operator for comparisons
    operator = Column(String(20))  # >=, <=, ==, IN, NOT_IN, etc.
    
    # Human-readable message template
    message_template = Column(Text, nullable=False)
    
    # Scoring weight (for fit score calculation)
    weight = Column(Float, default=1.0)
    
    is_active = Column(Boolean, default=True)
    
    # Relationships
    program = relationship("LenderProgram", back_populates="rules")
    
    def __repr__(self):
        return f"<PolicyRule(id={self.id}, type={self.rule_type}, severity={self.severity})>"
