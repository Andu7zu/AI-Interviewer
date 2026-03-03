import pytest

from app.services import llm_service
from app.services.llm_service import GroqLLMService


class _FakeResponse:
    def __init__(self, payload: dict, status_code: int = 200):
        self._payload = payload
        self.status_code = status_code
        self.text = str(payload)

    def raise_for_status(self):
        if self.status_code >= 400:
            raise llm_service.httpx.HTTPStatusError(
                "error",
                request=None,
                response=self,
            )

    def json(self):
        return self._payload


class _FakeAsyncClient:
    def __init__(self, timeout):
        self.timeout = timeout

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False

    async def post(self, url, json, headers):
        assert url == "https://api.groq.com/openai/v1/chat/completions"
        assert "Authorization" in headers
        assert json["model"] == "llama-3.1-8b-instant"
        return _FakeResponse(
            {
                "choices": [
                    {
                        "message": {
                            "content": "Hello from Groq.",
                        }
                    }
                ]
            }
        )


@pytest.mark.asyncio
async def test_groq_generate_returns_assistant_content(monkeypatch):
    monkeypatch.setattr(llm_service.httpx, "AsyncClient", _FakeAsyncClient)
    svc = GroqLLMService(api_key="test-key", model="llama-3.1-8b-instant")
    text = await svc.generate("Say hello")
    assert text == "Hello from Groq."


def test_factory_returns_groq_service(monkeypatch):
    monkeypatch.setattr(llm_service.settings, "llm_provider", "groq")
    monkeypatch.setattr(llm_service.settings, "llm_api_key", "test-key")
    monkeypatch.setattr(llm_service.settings, "llm_model", "llama-3.1-8b-instant")
    svc = llm_service.get_llm_service()
    assert isinstance(svc, GroqLLMService)
