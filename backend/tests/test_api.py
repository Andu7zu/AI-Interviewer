import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_topics(client):
    resp = await client.get("/api/topics")
    assert resp.status_code == 200
    topics = resp.json()
    assert len(topics) >= 1
    assert "title" in topics[0]


@pytest.mark.asyncio
async def test_topic_insights_endpoint(client):
    resp = await client.get("/api/topics/insights", params={"topic": "AI in the workplace"})
    assert resp.status_code == 200
    body = resp.json()
    assert "sample_size" in body
    assert "sentiment_percentages" in body


@pytest.mark.asyncio
async def test_start_and_answer(client):
    resp = await client.post("/api/interviews", json={"topic": "AI testing"})
    assert resp.status_code == 200
    data = resp.json()
    iid = data["interview_id"]
    assert data["question_number"] == 1

    resp2 = await client.post(
        f"/api/interviews/{iid}/answer",
        json={"answer": "This is my test answer."},
    )
    assert resp2.status_code == 200


@pytest.mark.asyncio
async def test_interview_not_found(client):
    resp = await client.post(
        "/api/interviews/nonexistent/answer",
        json={"answer": "test"},
    )
    assert resp.status_code == 404
