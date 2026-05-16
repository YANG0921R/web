from fastapi.testclient import TestClient
from app.repositories.question_repository import QuestionRepository


class TestHealthCheck:
    def test_health_check(self, client: TestClient):
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["version"] == "1.0.0"


class TestQuestionAPI:
    def test_create_question(self, client: TestClient):
        response = client.post("/api/questions", json={
            "type": "single",
            "category": "数学",
            "stem": "1+1等于多少？",
            "options": ["A. 1", "B. 2", "C. 3"],
            "answer": "B",
            "explanation": "1+1=2",
        })
        assert response.status_code == 201
        data = response.json()
        assert data["id"] is not None
        assert data["stem"] == "1+1等于多少？"
        assert data["category"] == "数学"
        assert data["type"] == "single"

    def test_list_questions(self, client: TestClient):
        client.post("/api/questions", json={
            "type": "single", "category": "数学", "stem": "题1", "options": [], "answer": "A",
        })
        client.post("/api/questions", json={
            "type": "single", "category": "英语", "stem": "题2", "options": [], "answer": "B",
        })

        response = client.get("/api/questions")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert len(data["items"]) == 2

    def test_list_questions_with_filters(self, client: TestClient):
        client.post("/api/questions", json={
            "type": "single", "category": "数学", "stem": "数学题", "options": [], "answer": "A",
        })
        client.post("/api/questions", json={
            "type": "judge", "category": "数学", "stem": "判断题", "options": [], "answer": "对",
        })

        response = client.get("/api/questions", params={"category": "数学", "question_type": "judge"})
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

        response = client.get("/api/questions", params={"search": "数学"})
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

    def test_get_question_by_id(self, client: TestClient):
        create_resp = client.post("/api/questions", json={
            "type": "single", "category": "数学", "stem": "特定题目", "options": [], "answer": "A",
        })
        qid = create_resp.json()["id"]

        response = client.get(f"/api/questions/{qid}")
        assert response.status_code == 200
        assert response.json()["stem"] == "特定题目"

    def test_get_question_not_found(self, client: TestClient):
        response = client.get("/api/questions/99999")
        assert response.status_code == 404

    def test_update_question(self, client: TestClient):
        create_resp = client.post("/api/questions", json={
            "type": "single", "category": "数学", "stem": "原题目", "options": [], "answer": "A",
        })
        qid = create_resp.json()["id"]

        response = client.put(f"/api/questions/{qid}", json={"stem": "更新后的题目", "answer": "B"})
        assert response.status_code == 200
        assert response.json()["stem"] == "更新后的题目"

    def test_update_question_not_found(self, client: TestClient):
        response = client.put("/api/questions/99999", json={"stem": "不存在"})
        assert response.status_code == 404

    def test_delete_question(self, client: TestClient):
        create_resp = client.post("/api/questions", json={
            "type": "single", "category": "数学", "stem": "待删除", "options": [], "answer": "A",
        })
        qid = create_resp.json()["id"]

        response = client.delete(f"/api/questions/{qid}")
        assert response.status_code == 204

        response = client.get(f"/api/questions/{qid}")
        assert response.status_code == 404

    def test_delete_question_not_found(self, client: TestClient):
        response = client.delete("/api/questions/99999")
        assert response.status_code == 404

    def test_toggle_wrong_status(self, client: TestClient):
        create_resp = client.post("/api/questions", json={
            "type": "single", "category": "数学", "stem": "错题", "options": [], "answer": "A",
        })
        qid = create_resp.json()["id"]

        response = client.patch(f"/api/questions/{qid}/wrong")
        assert response.status_code == 200
        assert response.json()["is_wrong"] is True

        response = client.patch(f"/api/questions/{qid}/wrong")
        assert response.status_code == 200
        assert response.json()["is_wrong"] is False

    def test_toggle_wrong_not_found(self, client: TestClient):
        response = client.patch("/api/questions/99999/wrong")
        assert response.status_code == 404

    def test_update_mastery(self, client: TestClient):
        create_resp = client.post("/api/questions", json={
            "type": "single", "category": "数学", "stem": "掌握度测试", "options": [], "answer": "A",
        })
        qid = create_resp.json()["id"]

        response = client.patch(f"/api/questions/{qid}/mastery", params={"mastery": 2})
        assert response.status_code == 200
        assert response.json()["mastery"] == 2

    def test_update_mastery_invalid(self, client: TestClient):
        create_resp = client.post("/api/questions", json={
            "type": "single", "category": "数学", "stem": "测试", "options": [], "answer": "A",
        })
        qid = create_resp.json()["id"]

        response = client.patch(f"/api/questions/{qid}/mastery", params={"mastery": 5})
        assert response.status_code == 422

    def test_update_mastery_not_found(self, client: TestClient):
        response = client.patch("/api/questions/99999/mastery", params={"mastery": 1})
        assert response.status_code == 404


class TestCategoryAPI:
    def test_list_categories_empty(self, client: TestClient):
        response = client.get("/api/categories")
        assert response.status_code == 200
        assert response.json()["items"] == []

    def test_create_and_list_categories(self, client: TestClient):
        response = client.post("/api/categories", json={"name": "数学"})
        assert response.status_code == 201
        assert response.json()["name"] == "数学"

        client.post("/api/questions", json={
            "type": "single", "category": "数学", "stem": "数学题",
            "options": [], "answer": "A",
        })
        response = client.get("/api/categories")
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["name"] == "数学"

    def test_create_duplicate_category(self, client: TestClient):
        client.post("/api/categories", json={"name": "数学"})
        response = client.post("/api/categories", json={"name": "数学"})
        assert response.status_code == 422

    def test_delete_category(self, client: TestClient):
        client.post("/api/categories", json={"name": "物理"})

        response = client.delete("/api/categories/物理")
        assert response.status_code == 204

        response = client.get("/api/categories")
        assert response.json()["items"] == []

    def test_delete_category_not_found(self, client: TestClient):
        response = client.delete("/api/categories/不存在")
        assert response.status_code == 404


class TestPracticeAPI:
    def test_generate_practice(self, client: TestClient, repository: QuestionRepository):
        for i in range(5):
            repository.create({
                "type": "single",
                "category": "数学",
                "stem": f"题{i+1}",
                "options": ["A. 选项", "B. 选项"],
                "answer": "A",
            })

        response = client.post("/api/practice/generate", json={
            "category": "all",
            "type": "all",
            "count": "3",
            "scope": "all",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert len(data["items"]) == 3

    def test_submit_practice(self, client: TestClient, repository: QuestionRepository):
        q1 = repository.create({
            "type": "single", "category": "数学", "stem": "1+1=",
            "options": ["A. 1", "B. 2"], "answer": "B",
        })
        q2 = repository.create({
            "type": "single", "category": "数学", "stem": "2+2=",
            "options": ["A. 3", "B. 4"], "answer": "B",
        })

        response = client.post("/api/practice/submit", json={
            "question_ids": [q1.id, q2.id],
            "user_answers": ["B", "A"],
        })
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert data["correct"] == 1
        assert data["incorrect"] == 1
        assert data["score"] == 50

    def test_submit_practice_nonexistent(self, client: TestClient):
        response = client.post("/api/practice/submit", json={
            "question_ids": [99999],
            "user_answers": ["A"],
        })
        assert response.status_code == 422


class TestStatsAPI:
    def test_stats_overview(self, client: TestClient):
        response = client.get("/api/stats/overview")
        assert response.status_code == 200
        data = response.json()
        assert "total_questions" in data
        assert "streak" in data

    def test_stats_distribution(self, client: TestClient, repository: QuestionRepository):
        repository.create({
            "type": "single", "category": "数学", "stem": "题1",
            "options": [], "answer": "A", "mastery": 2,
        })

        response = client.get("/api/stats/distribution")
        assert response.status_code == 200
        data = response.json()
        assert "category_distribution" in data
        assert "mastery_distribution" in data
        assert len(data["category_distribution"]) == 1
        assert data["category_distribution"][0]["label"] == "数学"