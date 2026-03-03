from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies import get_interview_service
from app.models.schemas import TopicInsightsResponse, TopicOption
from app.services.interview_service import InterviewService

router = APIRouter()

TOPIC_OPTIONS: list[TopicOption] = [
    TopicOption(
        id="ai-workplace",
        title="AI in the workplace",
        description="How automation is changing roles, teams, and decision-making.",
        icon="briefcase",
    ),
    TopicOption(
        id="productivity-tools",
        title="Productivity tools",
        description="What helps, what distracts, and how people build effective workflows.",
        icon="clock",
    ),
    TopicOption(
        id="scientific-research",
        title="Scientific research",
        description="The role of AI and modern tools in experiments, discovery, and rigor.",
        icon="flask",
    ),
    TopicOption(
        id="creative-work",
        title="Creative work",
        description="How designers, writers, and artists use tools without losing originality.",
        icon="palette",
    ),
    TopicOption(
        id="education-future",
        title="Future of education",
        description="Personalized learning, classroom technology, and skills for new careers.",
        icon="graduation-cap",
    ),
    TopicOption(
        id="home-life-tech",
        title="Technology at home",
        description="How smart devices and apps affect routines, privacy, and wellbeing.",
        icon="home",
    ),
]


@router.get("", response_model=list[TopicOption])
async def get_topics() -> list[TopicOption]:
    return TOPIC_OPTIONS


@router.get("/insights", response_model=TopicInsightsResponse)
async def get_topic_insights(
    topic: str = Query(..., min_length=1),
    service: InterviewService = Depends(get_interview_service),
) -> TopicInsightsResponse:
    return service.get_topic_insights(topic)


@router.get("/{topic_id}/insights", response_model=TopicInsightsResponse)
async def get_topic_insights_by_id(
    topic_id: str,
    service: InterviewService = Depends(get_interview_service),
) -> TopicInsightsResponse:
    topic = next((t for t in TOPIC_OPTIONS if t.id == topic_id), None)
    if topic is None:
        raise HTTPException(status_code=404, detail=f"Unknown topic id: {topic_id}")
    return service.get_topic_insights(topic.title)
