from sqlalchemy import Column, Integer, String, Boolean, Date, DateTime, Text, func
from ..database import Base


class StudyPlanORM(Base):
    __tablename__ = 'study_plans'

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, default='')
    completed = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())