import pytest
from app.services.question_service import QuestionService
from app.repositories.question_repository import QuestionRepository


class TestQuestionService:
    def test_get_questions_paginated(self, service: QuestionService, repository: QuestionRepository):
        for i in range(3):
            repository.create({
                "type": "single",
                "category": "数学",
                "stem": f"题{i+1}",
                "options": [],
                "answer": "A",
            })

        result = service.get_questions(page=1, page_size=2)
        assert result["total"] == 3
        assert len(result["items"]) == 2
        assert result["page"] == 1
        assert result["page_size"] == 2

        result = service.get_questions(page=2, page_size=2)
        assert len(result["items"]) == 1

    def test_get_question_by_id(self, service: QuestionService, repository: QuestionRepository):
        q = repository.create({
            "type": "single",
            "category": "数学",
            "stem": "测试题目",
            "options": ["A. 1", "B. 2"],
            "answer": "A",
        })
        found = service.get_question(q.id)
        assert found.id == q.id
        assert found.stem == "测试题目"

        with pytest.raises(ValueError, match="题目不存在"):
            service.get_question(99999)

    def test_create_question(self, service: QuestionService):
        data = {
            "type": "single",
            "category": "数学",
            "stem": "新题目",
            "options": ["A. 正确", "B. 错误"],
            "answer": "A",
            "explanation": "解析",
        }
        q = service.create_question(data)
        assert q.id is not None
        assert q.stem == "新题目"
        assert q.mastery == 0

    def test_update_question(self, service: QuestionService, repository: QuestionRepository):
        q = repository.create({
            "type": "single",
            "category": "数学",
            "stem": "原题目",
            "options": [],
            "answer": "A",
        })
        updated = service.update_question(q.id, {"stem": "更新后", "answer": "B"})
        assert updated.stem == "更新后"
        assert updated.answer == "B"

        with pytest.raises(ValueError, match="题目不存在"):
            service.update_question(99999, {"stem": "不存在"})

    def test_delete_question(self, service: QuestionService, repository: QuestionRepository):
        q = repository.create({
            "type": "single",
            "category": "数学",
            "stem": "待删除",
            "options": [],
            "answer": "A",
        })
        service.delete_question(q.id)
        assert repository.get_by_id(q.id) is None

        with pytest.raises(ValueError, match="题目不存在"):
            service.delete_question(99999)

    def test_toggle_wrong_status(self, service: QuestionService, repository: QuestionRepository):
        q = repository.create({
            "type": "single",
            "category": "数学",
            "stem": "错题测试",
            "options": [],
            "answer": "A",
        })
        result = service.toggle_wrong_status(q.id)
        assert result.is_wrong is True

        with pytest.raises(ValueError, match="题目不存在"):
            service.toggle_wrong_status(99999)

    def test_category_management(self, service: QuestionService, repository: QuestionRepository):
        categories = service.get_categories()
        assert categories == []

        result = service.create_category("数学")
        assert result["name"] == "数学"

        repository.create({
            "type": "single", "category": "数学", "stem": "数学题",
            "options": [], "answer": "A",
        })
        categories = service.get_categories()
        assert "数学" in categories

        service.delete_category("数学")
        categories = service.get_categories()
        assert "数学" in categories

        with pytest.raises(ValueError, match="分类不存在"):
            service.delete_category("不存在的分类")

    def test_generate_practice_set(self, service: QuestionService, repository: QuestionRepository):
        for i in range(5):
            repository.create({
                "type": "single",
                "category": "数学",
                "stem": f"题{i+1}",
                "options": [f"A. {i}", f"B. {i+1}"],
                "answer": "A",
                "mastery": 0,
            })

        practice = service.generate_practice_set(count=3)
        assert len(practice) == 3
        for q in practice:
            assert "id" in q
            assert "stem" in q
            assert "options" in q
            assert "answer" not in q

    def test_submit_practice_answers(self, service: QuestionService, repository: QuestionRepository):
        q1 = repository.create({
            "type": "single",
            "category": "数学",
            "stem": "1+1=",
            "options": ["A. 1", "B. 2", "C. 3"],
            "answer": "B",
            "mastery": 0,
        })
        q2 = repository.create({
            "type": "single",
            "category": "数学",
            "stem": "2+2=",
            "options": ["A. 2", "B. 3", "C. 4"],
            "answer": "C",
            "mastery": 0,
        })

        result = service.submit_practice_answers(
            question_ids=[q1.id, q2.id],
            user_answers=["B", "A"],
        )

        assert result["total"] == 2
        assert result["correct"] == 1
        assert result["incorrect"] == 1
        assert result["score"] == 50
        assert len(result["details"]) == 2
        assert result["details"][0]["is_correct"] is True
        assert result["details"][1]["is_correct"] is False

        updated1 = repository.get_by_id(q1.id)
        assert updated1.mastery == 1
        assert updated1.practiced is True

    def test_submit_practice_mismatched_length(self, service: QuestionService):
        with pytest.raises(ValueError, match="长度不匹配"):
            service.submit_practice_answers(
                question_ids=[1, 2, 3],
                user_answers=["A"],
            )

    def test_submit_practice_nonexistent_question(self, service: QuestionService):
        with pytest.raises(ValueError, match="题目不存在"):
            service.submit_practice_answers(
                question_ids=[99999],
                user_answers=["A"],
            )

    def test_get_stats_overview(self, service: QuestionService, repository: QuestionRepository):
        stats = service.get_stats_overview()
        assert "total_questions" in stats
        assert "streak" in stats
        assert stats["total_questions"] == 0

    def test_get_stats_distribution(self, service: QuestionService, repository: QuestionRepository):
        repository.create({
            "type": "single",
            "category": "数学",
            "stem": "题1",
            "options": [],
            "answer": "A",
            "mastery": 2,
        })

        dist = service.get_stats_distribution()
        assert "category_distribution" in dist
        assert "mastery_distribution" in dist
        assert len(dist["category_distribution"]) == 1
        assert dist["category_distribution"][0]["label"] == "数学"
        assert dist["category_distribution"][0]["count"] == 1