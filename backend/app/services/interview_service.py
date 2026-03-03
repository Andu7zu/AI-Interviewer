from __future__ import annotations

import uuid
import re
from datetime import datetime
from collections import Counter

from app.config import settings
from app.helpers.validators import sanitize_topic
from app.models.enums import InterviewStatus
from app.models.schemas import (
    AnalysisResult,
    Interview,
    QAPair,
    StartInterviewResponse,
    SubmitAnswerResponse,
    TopicInsightItem,
    TopicInsightsResponse,
)
from app.services.llm_service import BaseLLMService
from app.services.storage_service import StorageService
from app.utils.prompt_templates import (
    adaptive_question_prompt,
    interview_plan_prompt,
    summary_prompt,
)


class InterviewService:
    def __init__(
        self,
        llm_service: BaseLLMService,
        storage_service: StorageService,
        analysis_service: "AnalysisService",  # noqa: F821 — forward ref
    ):
        self._llm = llm_service
        self._storage = storage_service
        self._analysis = analysis_service

    async def start_interview(self, topic: str) -> StartInterviewResponse:
        topic = sanitize_topic(topic)
        interview_id = uuid.uuid4().hex

        prompt = interview_plan_prompt(topic, num_questions=settings.max_questions)
        questions = await self._llm.generate_questions(prompt)
        questions = questions[: settings.max_questions]

        if len(questions) < settings.min_questions:
            questions = self._fallback_questions(topic, settings.max_questions)

        questions = [q.format(topic=topic) for q in questions]

        interview = Interview(
            id=interview_id,
            topic=topic,
            status=InterviewStatus.IN_PROGRESS,
            planned_questions=questions,
            current_question_index=0,
            exchanges=[QAPair(question=questions[0])],
            created_at=datetime.utcnow(),
        )
        self._storage.save_interview(interview)

        return StartInterviewResponse(
            interview_id=interview_id,
            question=questions[0],
            question_number=1,
            total_questions=len(questions),
        )

    async def submit_answer(self, interview_id: str, answer: str) -> SubmitAnswerResponse:
        interview = self._storage.load_interview(interview_id)
        if interview is None:
            raise ValueError(f"Interview {interview_id} not found")
        if interview.status != InterviewStatus.IN_PROGRESS:
            raise ValueError(f"Interview {interview_id} is not in progress")

        idx = interview.current_question_index
        interview.exchanges[idx].answer = answer

        next_idx = idx + 1
        total = len(interview.planned_questions)

        if next_idx >= total:
            interview.status = InterviewStatus.SUMMARIZING
            interview.current_question_index = next_idx
            self._storage.save_interview(interview)

            await self._generate_summary(interview)

            return SubmitAnswerResponse(
                interview_id=interview_id,
                is_complete=True,
                question=None,
                question_number=next_idx,
                total_questions=total,
            )

        use_adaptive = len(interview.exchanges) >= 2
        if use_adaptive:
            exchanges_dicts = [ex.model_dump() for ex in interview.exchanges]
            remaining = total - next_idx
            prompt = adaptive_question_prompt(interview.topic, exchanges_dicts, remaining)
            try:
                next_question = (await self._llm.generate(prompt)).strip()
                if not next_question or len(next_question) < 5:
                    raise ValueError("too short")
            except Exception:
                next_question = interview.planned_questions[next_idx]
        else:
            next_question = interview.planned_questions[next_idx]

        interview.current_question_index = next_idx
        interview.exchanges.append(QAPair(question=next_question))
        self._storage.save_interview(interview)

        return SubmitAnswerResponse(
            interview_id=interview_id,
            is_complete=False,
            question=next_question,
            question_number=next_idx + 1,
            total_questions=total,
        )

    async def get_interview(self, interview_id: str) -> Interview | None:
        return self._storage.load_interview(interview_id)

    def list_interviews(self) -> list[Interview]:
        return self._storage.list_interviews()

    def get_topic_insights(self, topic: str) -> TopicInsightsResponse:
        normalized_target = self._normalize_topic(topic)
        completed = [
            iv for iv in self._storage.list_interviews()
            if iv.status == InterviewStatus.COMPLETED and iv.analysis and self._normalize_topic(iv.topic) == normalized_target
        ]

        sample_size = len(completed)
        if sample_size == 0:
            return TopicInsightsResponse(
                topic=topic,
                normalized_topic=normalized_target,
                sample_size=0,
                sentiment_percentages={"positive": 0.0, "neutral": 0.0, "negative": 0.0, "mixed": 0.0},
                top_themes=[],
                top_keywords=[],
                top_concerns=[],
                last_updated=None,
            )

        sentiment_counts = Counter(iv.analysis.sentiment.label.value for iv in completed if iv.analysis)
        sentiment_percentages = {
            label: round((sentiment_counts.get(label, 0) / sample_size) * 100, 1)
            for label in ("positive", "neutral", "negative", "mixed")
        }

        theme_counts = Counter(
            theme.strip() for iv in completed for theme in (iv.analysis.themes if iv.analysis else []) if theme.strip()
        )
        keyword_counts = Counter(
            kw.strip().lower() for iv in completed for kw in (iv.analysis.keywords if iv.analysis else []) if kw.strip()
        )
        concern_counts = Counter(
            kw for kw in keyword_counts
            if self._is_concern_phrase(kw)
        )

        last_updated = max((iv.completed_at for iv in completed if iv.completed_at), default=None)

        return TopicInsightsResponse(
            topic=topic,
            normalized_topic=normalized_target,
            sample_size=sample_size,
            sentiment_percentages=sentiment_percentages,
            top_themes=self._to_items(theme_counts, sample_size),
            top_keywords=self._to_items(keyword_counts, sample_size),
            top_concerns=self._to_items(concern_counts, sample_size),
            last_updated=last_updated,
        )

    # ── Private helpers ──

    async def _generate_summary(self, interview: Interview) -> None:
        exchanges_dicts = [ex.model_dump() for ex in interview.exchanges]
        prompt = summary_prompt(interview.topic, exchanges_dicts)
        summary_text = await self._llm.generate_summary(prompt)

        all_answers = " ".join(ex.answer for ex in interview.exchanges if ex.answer)
        analysis: AnalysisResult = await self._analysis.analyze(all_answers)

        interview.summary = summary_text
        interview.analysis = analysis
        interview.status = InterviewStatus.COMPLETED
        interview.completed_at = datetime.utcnow()
        self._storage.save_interview(interview)

        self._storage.save_summary(interview.id, {
            "interview_id": interview.id,
            "topic": interview.topic,
            "summary": summary_text,
            "analysis": analysis.model_dump(),
        })

    @staticmethod
    def _fallback_questions(topic: str, count: int) -> list[str]:
        base = [
            f"To start broadly, what first got you interested in {topic}, and why did it matter to you?",
            f"Thinking of a specific recent situation, how has {topic} affected your day-to-day decisions at work or in life?",
            f"What parts of {topic} feel most valuable to you right now, and what trade-offs come with those benefits?",
            f"Can you describe a moment where your view on {topic} changed, and what caused that shift?",
            f"What concerns or risks do you consider most important when people discuss {topic}?",
            f"What constraints (time, cost, skills, team dynamics, policy) shape how you approach {topic}?",
            f"When you made a difficult decision related to {topic}, what options did you weigh and why?",
            f"Looking ahead, what changes would you most like to see in how {topic} is used or discussed?",
        ]
        return base[:count]

    @staticmethod
    def _normalize_topic(topic: str) -> str:
        return re.sub(r"[^a-z0-9]+", " ", topic.lower()).strip()

    @staticmethod
    def _is_concern_phrase(phrase: str) -> bool:
        concern_markers = {
            "concern", "risk", "fear", "afraid", "anxious", "worry", "overreliant",
            "bias", "privacy", "security", "accuracy", "hallucination", "replace", "job loss",
        }
        return any(marker in phrase for marker in concern_markers)

    @staticmethod
    def _to_items(counter: Counter, sample_size: int, limit: int = 6) -> list[TopicInsightItem]:
        return [
            TopicInsightItem(
                label=label.title(),
                count=count,
                percentage=round((count / sample_size) * 100, 1) if sample_size else 0.0,
            )
            for label, count in counter.most_common(limit)
        ]
