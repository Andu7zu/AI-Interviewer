from datetime import datetime
from pydantic import BaseModel, Field
from app.models.enums import InterviewStatus, Sentiment


# ── Request models ──

class StartInterviewRequest(BaseModel):
    topic: str = Field(..., min_length=1, max_length=500)


class SubmitAnswerRequest(BaseModel):
    answer: str = Field(..., min_length=1, max_length=5000)


# ── Exchange / transcript items ──

class QAPair(BaseModel):
    question: str
    answer: str | None = None


# ── Analysis models ──

class SentimentResult(BaseModel):
    label: Sentiment = Sentiment.NEUTRAL
    score: float = 0.0


class AnalysisResult(BaseModel):
    sentiment: SentimentResult = Field(default_factory=SentimentResult)
    keywords: list[str] = Field(default_factory=list)
    themes: list[str] = Field(default_factory=list)


# ── Interview model (persisted as JSON) ──

class Interview(BaseModel):
    id: str
    topic: str
    status: InterviewStatus = InterviewStatus.PLANNING
    exchanges: list[QAPair] = Field(default_factory=list)
    planned_questions: list[str] = Field(default_factory=list)
    current_question_index: int = 0
    summary: str | None = None
    analysis: AnalysisResult | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: datetime | None = None


# ── Response models ──

class StartInterviewResponse(BaseModel):
    interview_id: str
    question: str
    question_number: int
    total_questions: int


class SubmitAnswerResponse(BaseModel):
    interview_id: str
    is_complete: bool
    question: str | None = None
    question_number: int
    total_questions: int


class InterviewSummaryResponse(BaseModel):
    interview_id: str
    topic: str
    summary: str
    analysis: AnalysisResult
    exchanges: list[QAPair]
    created_at: datetime
    completed_at: datetime | None


class InterviewListItem(BaseModel):
    id: str
    topic: str
    status: InterviewStatus
    question_count: int
    sentiment: Sentiment | None = None
    created_at: datetime
    completed_at: datetime | None


class TopicOption(BaseModel):
    id: str
    title: str
    description: str
    icon: str


class TopicInsightItem(BaseModel):
    label: str
    count: int
    percentage: float


class TopicInsightsResponse(BaseModel):
    topic: str
    normalized_topic: str
    sample_size: int
    sentiment_percentages: dict[str, float]
    top_themes: list[TopicInsightItem] = Field(default_factory=list)
    top_keywords: list[TopicInsightItem] = Field(default_factory=list)
    top_concerns: list[TopicInsightItem] = Field(default_factory=list)
    last_updated: datetime | None = None
