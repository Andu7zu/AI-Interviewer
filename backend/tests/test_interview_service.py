import pytest
from app.services.llm_service import PlaceholderLLMService
from app.services.storage_service import StorageService
from app.services.analysis_service import AnalysisService
from app.services.interview_service import InterviewService
from app.models.enums import InterviewStatus


@pytest.fixture
def svc(tmp_path):
    storage = StorageService(
        transcripts_dir=tmp_path / "transcripts",
        summaries_dir=tmp_path / "summaries",
    )
    llm = PlaceholderLLMService()
    analysis = AnalysisService(llm_service=llm)
    return InterviewService(llm_service=llm, storage_service=storage, analysis_service=analysis)


@pytest.mark.asyncio
async def test_start_interview(svc):
    resp = await svc.start_interview("AI in the workplace")
    assert resp.interview_id
    assert resp.question_number == 1
    assert resp.total_questions >= 3


@pytest.mark.asyncio
async def test_full_interview_flow(svc):
    start = await svc.start_interview("productivity tools")
    iid = start.interview_id

    for i in range(start.total_questions):
        resp = await svc.submit_answer(
            iid,
            f"My perspective on productivity tools is that collaboration, automation, and workflow design matter a lot in case {i + 1}.",
        )
        if resp.is_complete:
            break

    interview = await svc.get_interview(iid)
    assert interview.status == InterviewStatus.COMPLETED
    assert interview.summary is not None
    assert interview.analysis is not None
    assert len(interview.analysis.keywords) > 0


@pytest.mark.asyncio
async def test_list_interviews(svc):
    await svc.start_interview("topic A")
    await svc.start_interview("topic B")
    items = svc.list_interviews()
    assert len(items) >= 2


@pytest.mark.asyncio
async def test_topic_insights(svc):
    start = await svc.start_interview("AI in the workplace")
    iid = start.interview_id
    for i in range(start.total_questions):
        resp = await svc.submit_answer(
            iid,
            f"I see strong productivity gains but also worry about bias and overreliance in scenario {i + 1}.",
        )
        if resp.is_complete:
            break

    insights = svc.get_topic_insights("ai in the workplace")
    assert insights.sample_size >= 1
    assert "positive" in insights.sentiment_percentages
