"""
Pluggable LLM service with an abstract base and a placeholder implementation.

Set LLM_PROVIDER in .env to switch between providers:
  - "placeholder" (default): returns mock responses, no API key needed
  - "groq": real API calls via Groq OpenAI-compatible endpoint
"""

from __future__ import annotations

import json
import random
from abc import ABC, abstractmethod

import httpx

from app.config import settings


class BaseLLMService(ABC):
    """Interface every LLM provider must implement."""

    @abstractmethod
    async def generate(self, prompt: str) -> str:
        """Send a prompt and return the model's text response."""
        ...

    async def generate_questions(self, prompt: str) -> list[str]:
        raw = await self.generate(prompt)
        try:
            questions = json.loads(raw)
            if isinstance(questions, list):
                return [str(q) for q in questions]
        except json.JSONDecodeError:
            pass
        return [line.strip().lstrip("0123456789.-) ") for line in raw.splitlines() if line.strip()]

    async def generate_summary(self, prompt: str) -> str:
        return await self.generate(prompt)

    async def analyze_sentiment_raw(self, prompt: str) -> dict:
        raw = await self.generate(prompt)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {"label": "neutral", "score": 0.5}

    async def extract_keywords_raw(self, prompt: str) -> list[str]:
        raw = await self.generate(prompt)
        try:
            result = json.loads(raw)
            if isinstance(result, list):
                return [str(k) for k in result]
        except json.JSONDecodeError:
            pass
        return []


# ── Placeholder (no API key required) ──

_PLACEHOLDER_QUESTIONS: dict[str, list[str]] = {
    "default": [
        "Can you tell me about your experience with {topic} so far?",
        "What do you find most challenging about {topic}?",
        "How has {topic} changed your daily routine or workflow?",
        "What concerns, if any, do you have about the future of {topic}?",
        "Looking ahead, what would your ideal vision for {topic} look like?",
    ],
    "AI in the workplace": [
        "How do you currently use AI tools in your day-to-day work?",
        "Which tasks do you find AI most helpful for, and which do you prefer to do yourself?",
        "Have you noticed any changes in how your team collaborates since adopting AI?",
        "What worries you most about AI's growing role in your profession?",
        "If you could design the perfect AI assistant for your job, what would it do?",
    ],
    "productivity tools": [
        "What productivity tools do you rely on most, and why?",
        "Can you walk me through how a typical workday looks with these tools?",
        "Have you ever felt that a tool slowed you down rather than helping?",
        "How do you decide whether to adopt a new tool or stick with what you have?",
        "What does the ideal productivity setup look like for you in the next few years?",
    ],
    "scientific research": [
        "What area of research are you currently focused on?",
        "How do you approach the process of forming and testing hypotheses?",
        "What are the biggest bottlenecks in your research workflow today?",
        "How do you feel about using AI or automated tools for parts of your research?",
        "Where do you see the most exciting opportunities for technology to advance your field?",
    ],
}

_PLACEHOLDER_SUMMARIES = [
    "The interviewee shared thoughtful perspectives on {topic}. Key themes include "
    "a cautious optimism about new developments, practical concerns about implementation, "
    "and a desire for more human-centred approaches. Overall sentiment is mixed but "
    "leans positive. The interviewee particularly emphasised the importance of maintaining "
    "human oversight while embracing technological progress.",
]

_PLACEHOLDER_KEYWORDS = [
    "efficiency", "collaboration", "automation", "challenges", "innovation",
    "workflow", "adoption", "future", "productivity", "human oversight",
]


class PlaceholderLLMService(BaseLLMService):
    """Returns realistic-looking mock responses for development without an API key."""

    async def generate(self, prompt: str) -> str:
        return "This is a placeholder response."

    async def generate_questions(self, prompt: str) -> list[str]:
        for key, qs in _PLACEHOLDER_QUESTIONS.items():
            if key != "default" and key.lower() in prompt.lower():
                return qs
        return _PLACEHOLDER_QUESTIONS["default"]

    async def generate_summary(self, prompt: str) -> str:
        topic = "this topic"
        for key in _PLACEHOLDER_QUESTIONS:
            if key != "default" and key.lower() in prompt.lower():
                topic = key
                break
        return random.choice(_PLACEHOLDER_SUMMARIES).format(topic=topic)

    async def analyze_sentiment_raw(self, prompt: str) -> dict:
        return {"label": random.choice(["positive", "neutral", "mixed"]), "score": round(random.uniform(0.5, 0.95), 2)}

    async def extract_keywords_raw(self, prompt: str) -> list[str]:
        return random.sample(_PLACEHOLDER_KEYWORDS, k=min(6, len(_PLACEHOLDER_KEYWORDS)))


class GroqLLMService(BaseLLMService):
    """Groq-backed LLM service using the OpenAI-compatible chat completions API."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        timeout_seconds: float = 30.0,
    ):
        self._api_key = (api_key or settings.llm_api_key).strip()
        self._model = (model or settings.llm_model).strip()
        self._timeout_seconds = timeout_seconds

        if not self._api_key:
            raise ValueError("LLM_API_KEY is required when LLM_PROVIDER=groq")
        if not self._model:
            raise ValueError("LLM_MODEL is required when LLM_PROVIDER=groq")

    async def generate(self, prompt: str) -> str:
        payload = {
            "model": self._model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
        }
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
                response = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    json=payload,
                    headers=headers,
                )
                response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            detail = exc.response.text
            raise RuntimeError(f"Groq API error ({exc.response.status_code}): {detail}") from exc
        except httpx.HTTPError as exc:
            raise RuntimeError(f"Groq request failed: {exc}") from exc

        data = response.json()
        content = (
            data.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
        )
        if not content:
            raise RuntimeError("Groq response did not include assistant content")
        return content.strip()


# ── Factory ──

def get_llm_service() -> BaseLLMService:
    provider = settings.llm_provider.lower()
    if provider == "placeholder":
        return PlaceholderLLMService()
    if provider == "groq":
        return GroqLLMService()
    # Future: add OpenAI, Anthropic, HuggingFace implementations here.
    raise ValueError(f"Unknown LLM provider: {provider}")
