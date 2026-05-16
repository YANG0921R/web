from fastapi import Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..repositories.question_repository import QuestionRepository
from ..services.question_service import QuestionService
from ..repositories.study_plan_repository import StudyPlanRepository
from ..services.study_plan_service import StudyPlanService


def get_question_service(db: Session = Depends(get_db)) -> QuestionService:
    repository = QuestionRepository(db)
    return QuestionService(repository)


def get_study_plan_service(db: Session = Depends(get_db)) -> StudyPlanService:
    repository = StudyPlanRepository(db)
    return StudyPlanService(repository)
