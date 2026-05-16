from pydantic import BaseModel
from typing import Optional, List
from datetime import date


class StudyPlanCreate(BaseModel):
    date: date
    title: str
    description: str = ''


class StudyPlanUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class StudyPlanResponse(BaseModel):
    id: int
    date: str
    title: str
    description: str
    completed: bool
    created_at: Optional[str] = None

    model_config = {'from_attributes': True}