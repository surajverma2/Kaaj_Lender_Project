from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.db.base import Base, TimestampMixin


class Business(Base, TimestampMixin):
    """Business/Borrower entity"""
    __tablename__ = "businesses"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    industry = Column(String(100))  # NAICS code or category
    state = Column(String(2), nullable=False)  # US state code
    years_in_business = Column(Float, nullable=False)
    annual_revenue = Column(Float, nullable=False)
    entity_type = Column(String(50))  # LLC, Corp, Sole Proprietor, etc.
    
    # Relationships
    guarantors = relationship("PersonalGuarantor", back_populates="business", cascade="all, delete-orphan")
    credit = relationship("BusinessCredit", back_populates="business", uselist=False, cascade="all, delete-orphan")
    loan_requests = relationship("LoanRequest", back_populates="business", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Business(id={self.id}, name='{self.name}')>"
