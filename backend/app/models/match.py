from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from app.db.base import Base, TimestampMixin
from datetime import datetime


class MatchRun(Base, TimestampMixin):
    """Underwriting execution record"""
    __tablename__ = "match_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    loan_request_id = Column(Integer, ForeignKey("loan_requests.id", ondelete="CASCADE"), nullable=False)
    
    status = Column(String(20), default="pending")  # pending, running, completed, failed
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    error_message = Column(Text)
    
    # Retry tracking
    attempt_count = Column(Integer, default=1)
    
    # Relationships
    loan_request = relationship("LoanRequest", back_populates="match_runs")
    results = relationship("MatchResult", back_populates="match_run", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<MatchRun(id={self.id}, status='{self.status}', loan_request_id={self.loan_request_id})>"
