from datetime import datetime
from sqlalchemy import Column, Integer, String, BigInteger, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from ..database import Base


class Attachment(Base):
    __tablename__ = "attachments"

    id = Column(Integer, primary_key=True, index=True)
    test_case_id = Column(Integer, ForeignKey("test_cases.id", ondelete="CASCADE"), nullable=True, index=True)
    step_id = Column(Integer, ForeignKey("steps.id", ondelete="CASCADE"), nullable=True, index=True)

    name = Column(String(500), nullable=True)
    source = Column(String(255), nullable=True)  # Original filename from Allure
    content_type = Column(String(255), nullable=True)
    file_path = Column(String(1000), nullable=True)  # Relative path to stored file
    file_size = Column(BigInteger, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    test_case = relationship("TestCase", back_populates="attachments")
    step = relationship("Step", back_populates="attachments")
