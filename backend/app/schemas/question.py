from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class QuestionCreate(BaseModel):
    type: str = 'single'
    category: str = '未分类'
    stem: str
    options: List[str] = []
    answer: str = ''
    explanation: str = ''
    mastery: int = 0


class QuestionUpdate(BaseModel):
    type: Optional[str] = None
    category: Optional[str] = None
    stem: Optional[str] = None
    options: Optional[List[str]] = None
    answer: Optional[str] = None
    explanation: Optional[str] = None
    mastery: Optional[int] = None
    practiced: Optional[bool] = None


class QuestionResponse(BaseModel):
    id: int
    type: str
    category: str
    stem: str
    options: List[str]
    answer: str
    explanation: str
    mastery: int
    is_wrong: bool
    practiced: bool
    created_at: datetime

    model_config = {'from_attributes': True}


class CategoryCreate(BaseModel):
    name: str


class CategoryResponse(BaseModel):
    name: str


class PracticeGenerate(BaseModel):
    category: str = 'all'
    type: str = 'all'
    count: str = '10'
    scope: str = 'all'


class PracticeSubmit(BaseModel):
    question_ids: List[int]
    user_answers: List[str]


class PracticeResult(BaseModel):
    total: int
    correct: int
    incorrect: int
    score: int
    details: List[dict]


class StatsOverview(BaseModel):
    total_questions: int
    wrong_questions: int
    practiced_count: int
    mastered_count: int
    mastery_percent: int
    streak: int


class DistributionItem(BaseModel):
    label: str
    count: int


class StatsDistribution(BaseModel):
    category_distribution: List[DistributionItem]
    mastery_distribution: List[DistributionItem]
