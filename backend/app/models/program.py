from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.db.base import Base, TimestampMixin


class LenderProgram(Base, TimestampMixin):
    """Lender program/tier"""
    __tablename__ = "lender_programs"
    
    id = Column(Integer, primary_key=True, index=True)
    lender_id = Column(Integer, ForeignKey("lenders.id", ondelete="CASCADE"), nullable=False)
    
    name = Column(String(255), nullable=False)  # e.g., "Tier 1", "Start-up Program"
    tier_level = Column(Integer, default=1)  # Ranking/priority (1 = best)
    description = Column(Text)
    
    # Loan amount range
    min_amount = Column(Float)
    max_amount = Column(Float)
    
    is_active = Column(Boolean, default=True)
    
    # Relationships
    lender = relationship("Lender", back_populates="programs")
    rules = relationship("PolicyRule", back_populates="program", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<LenderProgram(id={self.id}, name='{self.name}', tier={self.tier_level})>"
