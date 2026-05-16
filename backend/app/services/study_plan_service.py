from typing import Optional, List
from datetime import date, timedelta
from ..repositories.study_plan_repository import StudyPlanRepository


class StudyPlanService:
    def __init__(self, repository: StudyPlanRepository):
        self.repository = repository

    def get_plans_by_date(self, plan_date: date) -> dict:
        items = self.repository.get_by_date(plan_date)
        stats = self.repository.get_stats_for_date(plan_date)
        return {'date': plan_date.isoformat(), 'items': [self._to_dict(p) for p in items], 'stats': stats}

    def get_plans_for_week(self, reference_date: date) -> list:
        monday = reference_date - timedelta(days=reference_date.weekday())
        plans = self.repository.get_date_range(monday, monday + timedelta(days=6))
        grouped = {}
        for p in plans:
            d = p.date.isoformat()
            if d not in grouped:
                grouped[d] = []
            grouped[d].append(self._to_dict(p))
        result = []
        for i in range(7):
            d = (monday + timedelta(days=i)).isoformat()
            day_plans = grouped.get(d, [])
            completed = sum(1 for p in day_plans if p['completed'])
            result.append({'date': d, 'items': day_plans, 'total': len(day_plans), 'completed': completed})
        return result

    def create_plan(self, data: dict) -> dict:
        plan = self.repository.create(data)
        return self._to_dict(plan)

    def update_plan(self, plan_id: int, data: dict) -> Optional[dict]:
        plan = self.repository.update(plan_id, data)
        return self._to_dict(plan) if plan else None

    def toggle_plan(self, plan_id: int) -> Optional[dict]:
        plan = self.repository.get_by_id(plan_id)
        if not plan:
            return None
        plan.completed = not plan.completed
        self.repository.db.commit()
        self.repository.db.refresh(plan)
        return self._to_dict(plan)

    def delete_plan(self, plan_id: int) -> bool:
        return self.repository.delete(plan_id)

    def _to_dict(self, plan) -> dict:
        return {
            'id': plan.id,
            'date': plan.date.isoformat(),
            'title': plan.title,
            'description': plan.description,
            'completed': plan.completed,
            'created_at': plan.created_at.isoformat() if plan.created_at else None,
        }