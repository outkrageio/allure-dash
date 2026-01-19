from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, BigInteger, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from ..database import Base


class Step(Base):
    __tablename__ = "steps"

    id = Column(Integer, primary_key=True, index=True)
    test_case_id = Column(Integer, ForeignKey("test_cases.id", ondelete="CASCADE"), nullable=False, index=True)
    parent_step_id = Column(Integer, ForeignKey("steps.id", ondelete="CASCADE"), nullable=True, index=True)

    name = Column(String(500), nullable=False)
    status = Column(String(20), nullable=True)  # passed, failed, broken, skipped, unknown
    status_message = Column(Text, nullable=True)
    status_trace = Column(Text, nullable=True)

    # Timing
    start_time = Column(DateTime, nullable=True)
    stop_time = Column(DateTime, nullable=True)
    duration_ms = Column(BigInteger, nullable=True)

    # Order
    sort_order = Column(Integer, default=0)

    # Relationships
    test_case = relationship("TestCase", back_populates="steps")
    parent_step = relationship("Step", remote_side=[id], backref="child_steps")
    attachments = relationship("Attachment", back_populates="step", cascade="all, delete-orphan")
