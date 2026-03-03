"""
Analysis service providing sentiment scoring and keyword extraction.

Uses local NLP libraries (TextBlob, RAKE) as the default, with an optional
LLM-based mode for higher-quality results.
"""

from __future__ import annotations

from textblob import TextBlob
from rake_nltk import Rake

from app.models.enums import Sentiment
from app.models.schemas import AnalysisResult, SentimentResult
from app.services.llm_service import BaseLLMService
from app.utils.prompt_templates import keyword_extraction_prompt, sentiment_prompt


class AnalysisService:
    def __init__(self, llm_service: BaseLLMService | None = None):
        self._llm = llm_service

    async def analyze(self, text: str) -> AnalysisResult:
        try:
            sentiment = await self._sentiment_llm(text)
        except Exception:
            sentiment = self._sentiment_local(text)

        try:
            keywords = await self._extract_keywords_llm(text)
            if not keywords:
                keywords = self._extract_keywords_local(text)
        except Exception:
            keywords = self._extract_keywords_local(text)

        keywords = self._normalize_keywords(keywords)
        themes = self._extract_themes(keywords)
        return AnalysisResult(sentiment=sentiment, keywords=keywords, themes=themes)

    # ── Sentiment ──

    async def _sentiment_llm(self, text: str) -> SentimentResult:
        if self._llm is None:
            return self._sentiment_local(text)
        prompt = sentiment_prompt(text[:2000])
        raw = await self._llm.analyze_sentiment_raw(prompt)
        try:
            label = Sentiment(raw.get("label", "neutral"))
        except ValueError:
            label = Sentiment.NEUTRAL
        score = float(raw.get("score", 0.5))
        return SentimentResult(label=label, score=round(score, 2))

    @staticmethod
    def _sentiment_local(text: str) -> SentimentResult:
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity  # -1.0 to 1.0

        if polarity > 0.15:
            label = Sentiment.POSITIVE
        elif polarity < -0.15:
            label = Sentiment.NEGATIVE
        else:
            label = Sentiment.NEUTRAL

        score = round(min(abs(polarity) + 0.5, 1.0), 2)
        return SentimentResult(label=label, score=score)

    # ── Keywords ──

    async def _extract_keywords_llm(self, text: str) -> list[str]:
        if self._llm is None:
            return self._extract_keywords_local(text)
        prompt = keyword_extraction_prompt(text[:2000])
        return await self._llm.extract_keywords_raw(prompt)

    @staticmethod
    def _extract_keywords_local(text: str, max_keywords: int = 10) -> list[str]:
        rake = Rake(max_length=3)
        rake.extract_keywords_from_text(text)
        ranked = rake.get_ranked_phrases()
        return ranked[:max_keywords]

    @staticmethod
    def _normalize_keywords(keywords: list[str], max_keywords: int = 10) -> list[str]:
        seen: set[str] = set()
        normalized: list[str] = []
        for kw in keywords:
            cleaned = " ".join(kw.strip().split())
            if not cleaned:
                continue
            key = cleaned.lower()
            if key in seen:
                continue
            seen.add(key)
            normalized.append(cleaned)
            if len(normalized) >= max_keywords:
                break
        return normalized

    @staticmethod
    def _extract_themes(keywords: list[str], max_themes: int = 4) -> list[str]:
        """Derive high-level themes from keywords (simple heuristic)."""
        if not keywords:
            return []
        return [kw.title() for kw in keywords[:max_themes]]
