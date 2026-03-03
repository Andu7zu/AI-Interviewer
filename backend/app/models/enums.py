from enum import Enum


class InterviewStatus(str, Enum):
    PLANNING = "planning"
    IN_PROGRESS = "in_progress"
    SUMMARIZING = "summarizing"
    COMPLETED = "completed"


class Sentiment(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MIXED = "mixed"
