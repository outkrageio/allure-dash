from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base


class Label(Base):
    __tablename__ = "labels"

    id = Column(Integer, primary_key=True, index=True)
    test_case_id = Column(Integer, ForeignKey("test_cases.id", ondelete="CASCADE"), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    value = Column(String(500), nullable=True)

    # Relationships
    test_case = relationship("TestCase", back_populates="labels")
