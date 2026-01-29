from sqlalchemy import Column, Integer, String, Boolean, Text
from sqlalchemy.orm import relationship
from app.db.base import Base, TimestampMixin


class Lender(Base, TimestampMixin):
    """Lender entity"""
    __tablename__ = "lenders"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True, index=True)
    description = Column(Text)
    contact_info = Column(Text)  # JSON or text with contact details
    is_active = Column(Boolean, default=True)
    
    # Relationships
    programs = relationship("LenderProgram", back_populates="lender", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Lender(id={self.id}, name='{self.name}')>"
