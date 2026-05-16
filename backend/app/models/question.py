from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, Index, func
from ..database import Base


class QuestionORM(Base):
    __tablename__ = 'questions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    type = Column(String(20), nullable=False, default='single')
    category = Column(String(50), nullable=False, default='未分类')
    stem = Column(String(2000), nullable=False)
    options = Column(JSON, nullable=False, default=list)
    answer = Column(String(500), nullable=False, default='')
    explanation = Column(String(2000), nullable=False, default='')
    mastery = Column(Integer, nullable=False, default=0)
    is_wrong = Column(Boolean, nullable=False, default=False)
    practiced = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    __table_args__ = (
        Index('idx_questions_category', 'category'),
        Index('idx_questions_type', 'type'),
        Index('idx_questions_is_wrong', 'is_wrong'),
    )


class CategoryORM(Base):
    __tablename__ = 'categories'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
