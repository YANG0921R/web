from typing import Optional, List
from datetime import date
from sqlalchemy.orm import Session
from ..models.study_plan import StudyPlanORM


class StudyPlanRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_date(self, plan_date: date) -> List[StudyPlanORM]:
        return self.db.query(StudyPlanORM).filter(
            StudyPlanORM.date == plan_date
        ).order_by(StudyPlanORM.created_at).all()

    def get_by_id(self, plan_id: int) -> Optional[StudyPlanORM]:
        return self.db.query(StudyPlanORM).filter(StudyPlanORM.id == plan_id).first()

    def create(self, data: dict) -> StudyPlanORM:
        plan = StudyPlanORM(**data)
        self.db.add(plan)
        self.db.commit()
        self.db.refresh(plan)
        return plan

    def update(self, plan_id: int, data: dict) -> Optional[StudyPlanORM]:
        plan = self.get_by_id(plan_id)
        if not plan:
            return None
        for key, value in data.items():
            if value is not None:
                setattr(plan, key, value)
        self.db.commit()
        self.db.refresh(plan)
        return plan

    def delete(self, plan_id: int) -> bool:
        plan = self.get_by_id(plan_id)
        if not plan:
            return False
        self.db.delete(plan)
        self.db.commit()
        return True

    def get_date_range(self, start_date: date, end_date: date) -> List[StudyPlanORM]:
        return self.db.query(StudyPlanORM).filter(
            StudyPlanORM.date >= start_date,
            StudyPlanORM.date <= end_date,
        ).order_by(StudyPlanORM.date, StudyPlanORM.created_at).all()

    def get_stats_for_date(self, plan_date: date) -> dict:
        plans = self.get_by_date(plan_date)
        total = len(plans)
        completed = sum(1 for p in plans if p.completed)
        return {'total': total, 'completed': completed, 'percent': round((completed / total) * 100) if total > 0 else 0}