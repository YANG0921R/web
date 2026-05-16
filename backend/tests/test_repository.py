from app.repositories.question_repository import QuestionRepository
from app.models.question import QuestionORM, CategoryORM


class TestQuestionRepository:
    def test_create_question(self, repository: QuestionRepository):
        data = {
            "type": "single",
            "category": "数学",
            "stem": "1+1等于多少？",
            "options": ["A. 1", "B. 2", "C. 3", "D. 4"],
            "answer": "B",
            "explanation": "1+1=2",
        }
        question = repository.create(data)
        assert question.id is not None
        assert question.stem == "1+1等于多少？"
        assert question.type == "single"
        assert question.category == "数学"
        assert question.answer == "B"

    def test_get_by_id(self, repository: QuestionRepository):
        data = {"type": "single", "category": "数学", "stem": "测试题目", "options": [], "answer": "A"}
        created = repository.create(data)
        found = repository.get_by_id(created.id)
        assert found is not None
        assert found.id == created.id
        assert found.stem == "测试题目"

        not_found = repository.get_by_id(99999)
        assert not_found is None

    def test_get_all_with_pagination(self, repository: QuestionRepository):
        for i in range(5):
            repository.create({
                "type": "single",
                "category": "数学",
                "stem": f"题目{i+1}",
                "options": [],
                "answer": "A",
            })

        items, total = repository.get_all(skip=0, limit=2)
        assert total == 5
        assert len(items) == 2

        items, total = repository.get_all(skip=2, limit=10)
        assert total == 5
        assert len(items) == 3

    def test_get_all_with_filters(self, repository: QuestionRepository):
        repository.create({"type": "single", "category": "数学", "stem": "数学题", "options": [], "answer": "A"})
        repository.create({"type": "single", "category": "英语", "stem": "英语题", "options": [], "answer": "B"})
        repository.create({"type": "judge", "category": "数学", "stem": "判断题", "options": [], "answer": "对"})

        items, total = repository.get_all(category="数学")
        assert total == 2

        items, total = repository.get_all(question_type="judge")
        assert total == 1

        items, total = repository.get_all(search="英语")
        assert total == 1

    def test_update_question(self, repository: QuestionRepository):
        question = repository.create({
            "type": "single",
            "category": "数学",
            "stem": "原题目",
            "options": [],
            "answer": "A",
        })
        updated = repository.update(question.id, {"stem": "更新后的题目", "answer": "B"})
        assert updated is not None
        assert updated.stem == "更新后的题目"
        assert updated.answer == "B"

        not_found = repository.update(99999, {"stem": "不存在"})
        assert not_found is None

    def test_delete_question(self, repository: QuestionRepository):
        question = repository.create({
            "type": "single",
            "category": "数学",
            "stem": "待删除",
            "options": [],
            "answer": "A",
        })
        assert repository.delete(question.id) is True
        assert repository.get_by_id(question.id) is None

        assert repository.delete(99999) is False

    def test_toggle_wrong_status(self, repository: QuestionRepository):
        question = repository.create({
            "type": "single",
            "category": "数学",
            "stem": "错题测试",
            "options": [],
            "answer": "A",
        })
        assert question.is_wrong is False

        toggled = repository.toggle_wrong_status(question.id)
        assert toggled.is_wrong is True

        toggled = repository.toggle_wrong_status(question.id)
        assert toggled.is_wrong is False

        not_found = repository.toggle_wrong_status(99999)
        assert not_found is None

    def test_create_category(self, repository: QuestionRepository):
        category = repository.create_category("数学")
        assert category.name == "数学"
        assert category.id is not None

    def test_create_duplicate_category(self, repository: QuestionRepository):
        from sqlalchemy.exc import SQLAlchemyError
        repository.create_category("数学")
        import pytest
        with pytest.raises(SQLAlchemyError):
            repository.create_category("数学")

    def test_delete_category(self, repository: QuestionRepository):
        repository.create_category("物理")
        assert repository.delete_category("物理") is True
        assert repository.delete_category("不存在") is False

    def test_get_category_counts(self, repository: QuestionRepository):
        repository.create({"type": "single", "category": "数学", "stem": "题1", "options": [], "answer": "A"})
        repository.create({"type": "single", "category": "数学", "stem": "题2", "options": [], "answer": "A"})
        repository.create({"type": "single", "category": "英语", "stem": "题3", "options": [], "answer": "B"})

        counts = repository.get_category_counts()
        assert len(counts) == 2
        for item in counts:
            if item["label"] == "数学":
                assert item["count"] == 2
            elif item["label"] == "英语":
                assert item["count"] == 1

    def test_get_mastery_distribution(self, repository: QuestionRepository):
        for mastery in range(4):
            repository.create({
                "type": "single",
                "category": "测试",
                "stem": f"掌握度{mastery}",
                "options": [],
                "answer": "A",
                "mastery": mastery,
            })

        dist = repository.get_mastery_distribution()
        assert len(dist) == 4
        for item in dist:
            assert item["count"] == 1

    def test_get_stats_overview(self, repository: QuestionRepository):
        stats = repository.get_stats_overview()
        assert stats["total_questions"] == 0
        assert stats["mastery_percent"] == 0

        repository.create({"type": "single", "category": "数学", "stem": "题1", "options": [], "answer": "A", "mastery": 2, "is_wrong": False, "practiced": True})
        repository.create({"type": "single", "category": "数学", "stem": "题2", "options": [], "answer": "A", "mastery": 0, "is_wrong": True, "practiced": False})

        stats = repository.get_stats_overview()
        assert stats["total_questions"] == 2
        assert stats["wrong_questions"] == 1
        assert stats["practiced_count"] == 1
        assert stats["mastered_count"] == 1
        assert stats["mastery_percent"] == 50

    def test_get_random_questions(self, repository: QuestionRepository):
        for i in range(5):
            repository.create({
                "type": "single",
                "category": "数学" if i < 3 else "英语",
                "stem": f"题{i+1}",
                "options": [],
                "answer": "A",
            })

        questions = repository.get_random_questions(count=3)
        assert len(questions) == 3

        questions = repository.get_random_questions(count=3, category="数学")
        assert len(questions) == 3

        questions = repository.get_random_questions(count=10)
        assert len(questions) == 5

        questions = repository.get_random_questions(count=3, scope="wrong")
        assert len(questions) == 0

    def test_get_random_questions_with_wrong_scope(self, repository: QuestionRepository):
        repository.create({
            "type": "single",
            "category": "数学",
            "stem": "错题",
            "options": [],
            "answer": "A",
            "is_wrong": True,
        })
        repository.create({
            "type": "single",
            "category": "数学",
            "stem": "非错题",
            "options": [],
            "answer": "A",
            "is_wrong": False,
        })

        questions = repository.get_random_questions(count=5, scope="wrong")
        assert len(questions) == 1
        assert questions[0].is_wrong is True

    def test_batch_update_mastery(self, repository: QuestionRepository):
        q1 = repository.create({"type": "single", "category": "数学", "stem": "题1", "options": [], "answer": "A"})
        q2 = repository.create({"type": "single", "category": "数学", "stem": "题2", "options": [], "answer": "B"})

        repository.batch_update_mastery([(q1.id, 2), (q2.id, 1)])

        updated1 = repository.get_by_id(q1.id)
        updated2 = repository.get_by_id(q2.id)
        assert updated1.mastery == 2
        assert updated1.practiced is True
        assert updated1.is_wrong is False
        assert updated2.mastery == 1
        assert updated2.practiced is True
        assert updated2.is_wrong is True

    def test_get_category_names(self, repository: QuestionRepository):
        names = repository.get_category_names()
        assert names == []

        repository.create({"type": "single", "category": "数学", "stem": "题", "options": [], "answer": "A"})
        repository.create({"type": "single", "category": "英语", "stem": "题", "options": [], "answer": "A"})

        names = repository.get_category_names()
        assert "数学" in names
        assert "英语" in names