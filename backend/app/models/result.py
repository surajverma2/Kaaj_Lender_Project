from sqlalchemy import Column, Integer, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy.orm import relationship
from app.db.base import Base, TimestampMixin
from datetime import datetime


class MatchResult(Base, TimestampMixin):
    """Per-lender matching result"""
    __tablename__ = "match_results"
    
    id = Column(Integer, primary_key=True, index=True)
    match_run_id = Column(Integer, ForeignKey("match_runs.id", ondelete="CASCADE"), nullable=False)
    lender_id = Column(Integer, ForeignKey("lenders.id", ondelete="CASCADE"), nullable=False)
    program_id = Column(Integer, ForeignKey("lender_programs.id", ondelete="SET NULL"))
    
    is_eligible = Column(Boolean, nullable=False)
    fit_score = Column(Float, default=0.0)  # 0-100 score
    
    # Detailed reasoning (JSON arrays)
    reasons_met = Column(JSON, default=list)  # List of passed criteria
    reasons_failed = Column(JSON, default=list)  # List of failed criteria with messages
    
    evaluated_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    match_run = relationship("MatchRun", back_populates="results")
    lender = relationship("Lender")
    program = relationship("LenderProgram")
    
    def __repr__(self):
        return f"<MatchResult(id={self.id}, lender_id={self.lender_id}, eligible={self.is_eligible}, score={self.fit_score})>"
