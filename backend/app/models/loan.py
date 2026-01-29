from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base, TimestampMixin
from datetime import datetime


class LoanRequest(Base, TimestampMixin):
    """Loan application request"""
    __tablename__ = "loan_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False)
    
    # Loan details
    amount = Column(Float, nullable=False)
    term_months = Column(Integer, nullable=False)
    
    # Equipment details
    equipment_type = Column(String(100), nullable=False)  # Class 8 Truck, Construction Equipment, etc.
    equipment_year = Column(Integer)  # Year of manufacture
    equipment_cost = Column(Float)  # Total equipment cost
    equipment_condition = Column(String(20))  # New, Used
    use_case = Column(String(255))  # Description of use
    
    # Status
    status = Column(String(20), default="draft")  # draft, submitted, matched, rejected
    
    # Relationships
    business = relationship("Business", back_populates="loan_requests")
    match_runs = relationship("MatchRun", back_populates="loan_request", cascade="all, delete-orphan")
    
    @property
    def equipment_age(self) -> int:
        """Calculate equipment age"""
        if self.equipment_year:
            return datetime.now().year - self.equipment_year
        return 0
    
    @property
    def ltv_ratio(self) -> float:
        """Calculate loan-to-value ratio"""
        if self.equipment_cost and self.equipment_cost > 0:
            return (self.amount / self.equipment_cost) * 100
        return 0.0
    
    def __repr__(self):
        return f"<LoanRequest(id={self.id}, amount=${self.amount}, status='{self.status}')>"
