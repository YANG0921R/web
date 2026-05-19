from typing import Optional, List, Tuple
from sqlalchemy import func
from sqlalchemy.orm import Session
from ..models.question import QuestionORM, CategoryORM


class QuestionRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(
        self,
        category: Optional[str] = None,
        question_type: Optional[str] = None,
        search: Optional[str] = None,
        question_ids: Optional[List[int]] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> Tuple[List[QuestionORM], int]:
        query = self.db.query(QuestionORM)
        if question_ids:
            query = query.filter(QuestionORM.id.in_(question_ids))
        elif category and category != 'all':
            query = query.filter(QuestionORM.category == category)
        if question_type and question_type != 'all':
            query = query.filter(QuestionORM.type == question_type)
        if search:
            query = query.filter(QuestionORM.stem.ilike(f'%{search}%'))
        total = query.count()
        items = query.order_by(QuestionORM.created_at.desc()).offset(skip).limit(limit).all()
        return items, total

    def get_by_id(self, question_id: int) -> Optional[QuestionORM]:
        return self.db.query(QuestionORM).filter(QuestionORM.id == question_id).first()

    def create(self, data: dict) -> QuestionORM:
        question = QuestionORM(**data)
        self.db.add(question)
        self.db.commit()
        self.db.refresh(question)
        return question

    def update(self, question_id: int, data: dict) -> Optional[QuestionORM]:
        question = self.get_by_id(question_id)
        if not question:
            return None
        for key, value in data.items():
            if value is not None:
                setattr(question, key, value)
        self.db.commit()
        self.db.refresh(question)
        return question

    def delete(self, question_id: int) -> bool:
        question = self.get_by_id(question_id)
        if not question:
            return False
        self.db.delete(question)
        self.db.commit()
        return True

    def toggle_wrong_status(self, question_id: int) -> Optional[QuestionORM]:
        question = self.get_by_id(question_id)
        if not question:
            return None
        question.is_wrong = not question.is_wrong
        self.db.commit()
        self.db.refresh(question)
        return question

    def get_category_counts(self) -> List[dict]:
        results = (
            self.db.query(QuestionORM.category, func.count(QuestionORM.id).label('count'))
            .group_by(QuestionORM.category)
            .all()
        )
        return [{'label': r.category, 'count': r.count} for r in results]

    def get_mastery_distribution(self) -> List[dict]:
        labels = ['未掌握', '有点印象', '基本掌握', '完全掌握']
        distribution = []
        for level, label in enumerate(labels):
            count = self.db.query(func.count(QuestionORM.id)).filter(QuestionORM.mastery == level).scalar() or 0
            distribution.append({'label': label, 'count': count})
        return distribution

    def get_stats_overview(self) -> dict:
        total = self.db.query(func.count(QuestionORM.id)).scalar() or 0
        wrong = self.db.query(func.count(QuestionORM.id)).filter(QuestionORM.is_wrong.is_(True)).scalar() or 0
        practiced = self.db.query(func.count(QuestionORM.id)).filter(QuestionORM.practiced.is_(True)).scalar() or 0
        mastered = self.db.query(func.count(QuestionORM.id)).filter(QuestionORM.mastery >= 2).scalar() or 0
        mastery_percent = round((mastered / total) * 100) if total > 0 else 0
        return {
            'total_questions': total,
            'wrong_questions': wrong,
            'practiced_count': practiced,
            'mastered_count': mastered,
            'mastery_percent': mastery_percent,
        }

    def get_random_questions(
        self,
        count: int,
        category: Optional[str] = None,
        question_type: Optional[str] = None,
        scope: str = 'all',
    ) -> List[QuestionORM]:
        query = self.db.query(QuestionORM)
        if category and category != 'all':
            query = query.filter(QuestionORM.category == category)
        if question_type and question_type != 'all':
            query = query.filter(QuestionORM.type == question_type)
        if scope == 'wrong':
            query = query.filter(QuestionORM.is_wrong.is_(True))
        elif scope in ('new', 'unpracticed'):
            query = query.filter(QuestionORM.practiced.is_(False))
        total = query.count()
        if total == 0:
            return []
        actual_count = min(count, total)
        return query.order_by(func.random()).limit(actual_count).all()

    def batch_update_mastery(self, updates: List[Tuple[int, int]]) -> None:
        for question_id, mastery in updates:
            self.db.query(QuestionORM).filter(QuestionORM.id == question_id).update(
                {'mastery': max(0, min(3, mastery)), 'practiced': True,
                 'is_wrong': mastery < 2}
            )
        self.db.commit()

    def get_category_names(self) -> List[str]:
        results = self.db.query(QuestionORM.category).distinct().order_by(QuestionORM.category).all()
        return [r.category for r in results]

    def create_category(self, name: str) -> CategoryORM:
        from sqlalchemy.exc import SQLAlchemyError
        category = CategoryORM(name=name)
        self.db.add(category)
        try:
            self.db.commit()
            self.db.refresh(category)
            return category
        except SQLAlchemyError:
            self.db.rollback()
            raise

    def delete_category(self, name: str) -> bool:
        category = self.db.query(CategoryORM).filter(CategoryORM.name == name).first()
        if not category:
            return False
        self.db.delete(category)
        self.db.commit()
        return True
