from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base, TimestampMixin


class BusinessCredit(Base, TimestampMixin):
    """Business credit information"""
    __tablename__ = "business_credits"
    
    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # Credit scores
    paynet_score = Column(Integer)  # PayNet score
    transunion_score = Column(Integer)  # Transunion business credit score
    
    # Credit history
    tradeline_count = Column(Integer, default=0)  # Number of trade lines
    derogatory_count = Column(Integer, default=0)  # Number of derogatory marks
    
    # Relationships
    business = relationship("Business", back_populates="credit")
    
    def __repr__(self):
        return f"<BusinessCredit(id={self.id}, paynet={self.paynet_score}, transunion={self.transunion_score})>"
