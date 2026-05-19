import json
import os
from datetime import date, datetime
from typing import List, Optional
from ..config import BASE_DIR
from ..repositories.question_repository import QuestionRepository

STREAK_FILE = os.path.join(BASE_DIR, 'data', 'streak.json')


def _load_streak() -> dict:
    os.makedirs(os.path.dirname(STREAK_FILE), exist_ok=True)
    if not os.path.exists(STREAK_FILE):
        data = {'streak': 0, 'last_practice_date': None}
        with open(STREAK_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f)
        return data
    with open(STREAK_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def _save_streak(data: dict) -> None:
    with open(STREAK_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _update_streak() -> int:
    data = _load_streak()
    today = date.today()
    last_str = data.get('last_practice_date')
    if last_str:
        last_date = datetime.strptime(last_str, '%Y-%m-%d').date()
        delta = (today - last_date).days
        if delta == 1:
            data['streak'] = data.get('streak', 0) + 1
        elif delta == 0:
            pass
        else:
            data['streak'] = 1
    else:
        data['streak'] = 1
    data['last_practice_date'] = today.strftime('%Y-%m-%d')
    _save_streak(data)
    return data['streak']


def get_streak() -> int:
    data = _load_streak()
    last_str = data.get('last_practice_date')
    if last_str:
        last_date = datetime.strptime(last_str, '%Y-%m-%d').date()
        delta = (date.today() - last_date).days
        if delta > 1:
            return 0
    return data.get('streak', 0)


class QuestionService:
    def __init__(self, repository: QuestionRepository):
        self.repo = repository

    def get_questions(
        self, category: Optional[str] = None, question_type: Optional[str] = None,
        search: Optional[str] = None, question_ids: Optional[List[int]] = None,
        page: int = 1, page_size: int = 100
    ) -> dict:
        skip = (page - 1) * page_size
        items, total = self.repo.get_all(category=category, question_type=question_type, search=search, question_ids=question_ids, skip=skip, limit=page_size)
        return {'items': items, 'total': total, 'page': page, 'page_size': page_size}

    def get_question(self, question_id: int):
        q = self.repo.get_by_id(question_id)
        if not q:
            raise ValueError(f'题目不存在: id={question_id}')
        return q

    def create_question(self, data: dict):
        return self.repo.create(data)

    def update_question(self, question_id: int, data: dict):
        q = self.repo.update(question_id, data)
        if not q:
            raise ValueError(f'题目不存在: id={question_id}')
        return q

    def delete_question(self, question_id: int) -> None:
        if not self.repo.delete(question_id):
            raise ValueError(f'题目不存在: id={question_id}')

    def toggle_wrong_status(self, question_id: int):
        q = self.repo.toggle_wrong_status(question_id)
        if not q:
            raise ValueError(f'题目不存在: id={question_id}')
        return q

    def get_categories(self) -> List[str]:
        return self.repo.get_category_names()

    def create_category(self, name: str) -> dict:
        return {'name': self.repo.create_category(name).name}

    def delete_category(self, name: str) -> None:
        if not self.repo.delete_category(name):
            raise ValueError(f'分类不存在: {name}')

    def generate_practice_set(self, category: str = 'all', question_type: str = 'all', count: int = 10, scope: str = 'all') -> List[dict]:
        questions = self.repo.get_random_questions(count=count, category=category, question_type=question_type, scope=scope)
        return [{'id': q.id, 'type': q.type, 'category': q.category, 'stem': q.stem, 'options': q.options, 'mastery': q.mastery} for q in questions]

    def submit_practice_answers(self, question_ids: List[int], user_answers: List[str]) -> dict:
        if len(question_ids) != len(user_answers):
            raise ValueError('题目ID列表与答案列表长度不匹配')
        details = []
        correct_count = 0
        mastery_updates = []
        for qid, ua in zip(question_ids, user_answers):
            question = self.repo.get_by_id(qid)
            if not question:
                raise ValueError(f'题目不存在: id={qid}')
            is_correct = question.answer.strip() == ua.strip()
            if is_correct:
                correct_count += 1
            current = question.mastery
            new_mastery = min(3, current + 1) if is_correct else max(0, current - 1)
            mastery_updates.append((qid, new_mastery))
            details.append({
                'question_id': qid, 'correct_answer': question.answer,
                'user_answer': ua, 'is_correct': is_correct,
                'mastery_before': current, 'mastery_after': new_mastery,
            })
        self.repo.batch_update_mastery(mastery_updates)
        total = len(question_ids)
        return {
            'total': total, 'correct': correct_count,
            'incorrect': total - correct_count,
            'score': round((correct_count / total) * 100) if total > 0 else 0,
            'details': details, 'streak': _update_streak(),
        }

    def get_stats_overview(self) -> dict:
        stats = self.repo.get_stats_overview()
        stats['streak'] = get_streak()
        return stats

    def get_stats_distribution(self) -> dict:
        return {
            'category_distribution': self.repo.get_category_counts(),
            'mastery_distribution': self.repo.get_mastery_distribution(),
        }
