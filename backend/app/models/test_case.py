from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, BigInteger, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from ..database import Base


class TestCase(Base):
    __tablename__ = "test_cases"

    id = Column(Integer, primary_key=True, index=True)
    test_run_id = Column(Integer, ForeignKey("test_runs.id", ondelete="CASCADE"), nullable=False, index=True)

    # Allure identifiers
    uuid = Column(String(255), nullable=True)
    history_id = Column(String(255), nullable=True, index=True)
    test_case_id = Column(String(255), nullable=True)

    # Test info
    name = Column(String(500), nullable=False)
    full_name = Column(String(1000), nullable=True)
    description = Column(Text, nullable=True)
    description_html = Column(Text, nullable=True)

    # Status
    status = Column(String(20), nullable=False, index=True)  # passed, failed, broken, skipped, unknown
    status_message = Column(Text, nullable=True)
    status_trace = Column(Text, nullable=True)
    stage = Column(String(50), nullable=True)

    # Timing
    start_time = Column(DateTime, nullable=True)
    stop_time = Column(DateTime, nullable=True)
    duration_ms = Column(BigInteger, nullable=True)

    # JSON fields
    parameters = Column(JSON, nullable=True)
    links = Column(JSON, nullable=True)

    # Relationships
    test_run = relationship("TestRun", back_populates="test_cases")
    labels = relationship("Label", back_populates="test_case", cascade="all, delete-orphan")
    steps = relationship("Step", back_populates="test_case", cascade="all, delete-orphan")
    attachments = relationship("Attachment", back_populates="test_case", cascade="all, delete-orphan")
