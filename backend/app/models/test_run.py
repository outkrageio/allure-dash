from datetime import datetime
from sqlalchemy import Column, Integer, BigInteger, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from ..database import Base


class TestRun(Base):
    __tablename__ = "test_runs"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    # Counts
    total_count = Column(Integer, default=0)
    passed_count = Column(Integer, default=0)
    failed_count = Column(Integer, default=0)
    broken_count = Column(Integer, default=0)
    skipped_count = Column(Integer, default=0)
    unknown_count = Column(Integer, default=0)

    # Duration in milliseconds
    duration_ms = Column(BigInteger, default=0)

    # Additional metadata (optional)
    metadata_ = Column("metadata", JSON, nullable=True)

    # Relationships
    project = relationship("Project", back_populates="test_runs")
    test_cases = relationship("TestCase", back_populates="test_run", cascade="all, delete-orphan")
