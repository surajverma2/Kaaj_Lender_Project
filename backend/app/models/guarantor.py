from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base, TimestampMixin


class PersonalGuarantor(Base, TimestampMixin):
    """Personal guarantor credit information"""
    __tablename__ = "personal_guarantors"
    
    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False)
    
    # Personal info
    name = Column(String(255), nullable=False)
    ownership_percentage = Column(Float)  # Percentage ownership in business
    
    # Credit info
    fico_score = Column(Integer)
    bankruptcy_flag = Column(Boolean, default=False)
    chargeoff_flag = Column(Boolean, default=False)
    delinquency_count = Column(Integer, default=0)  # Number of delinquencies
    
    # Residence
    years_at_residence = Column(Float)
    homeownership_status = Column(String(20))  # Own, Rent, Other
    
    # Relationships
    business = relationship("Business", back_populates="guarantors")
    
    def __repr__(self):
        return f"<PersonalGuarantor(id={self.id}, name='{self.name}', fico={self.fico_score})>"
