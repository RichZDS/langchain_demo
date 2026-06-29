from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_article_lifecycle() -> None:
    create_response = client.post(
        "/api/v1/articles",
        json={
            "topic": "如何建立有效的学习系统",
            "purpose": "知识分享",
            "audience": "大学生",
            "style": "通俗易懂",
            "target_length": 1000,
            "keywords": ["目标", "反馈", "复盘"],
        },
    )
    assert create_response.status_code == 201
    article = create_response.json()
    assert article["title"]
    assert article["content"]

    article_id = article["id"]
    assert client.get(f"/api/v1/articles/{article_id}").status_code == 200
    assert client.get("/api/v1/articles").json()["total"] >= 1
    assert client.delete(f"/api/v1/articles/{article_id}").status_code == 204
    assert client.get(f"/api/v1/articles/{article_id}").status_code == 404
