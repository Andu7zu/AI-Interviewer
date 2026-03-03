from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_interview_service
from app.models.enums import InterviewStatus
from app.models.schemas import (
    Interview,
    InterviewListItem,
    InterviewSummaryResponse,
    StartInterviewRequest,
    StartInterviewResponse,
    SubmitAnswerRequest,
    SubmitAnswerResponse,
)
from app.services.interview_service import InterviewService

router = APIRouter()


@router.post("", response_model=StartInterviewResponse)
async def start_interview(
    payload: StartInterviewRequest,
    service: InterviewService = Depends(get_interview_service),
) -> StartInterviewResponse:
    try:
        return await service.start_interview(payload.topic)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/{interview_id}/answer", response_model=SubmitAnswerResponse)
async def submit_answer(
    interview_id: str,
    payload: SubmitAnswerRequest,
    service: InterviewService = Depends(get_interview_service),
) -> SubmitAnswerResponse:
    try:
        return await service.submit_answer(interview_id, payload.answer)
    except ValueError as exc:
        detail = str(exc)
        status_code = 404 if "not found" in detail.lower() else 400
        raise HTTPException(status_code=status_code, detail=detail) from exc


@router.get("/{interview_id}/summary", response_model=InterviewSummaryResponse)
async def get_summary(
    interview_id: str,
    service: InterviewService = Depends(get_interview_service),
) -> InterviewSummaryResponse:
    interview = await service.get_interview(interview_id)
    if interview is None:
        raise HTTPException(status_code=404, detail=f"Interview {interview_id} not found")
    if interview.status != InterviewStatus.COMPLETED or not interview.summary or not interview.analysis:
        raise HTTPException(status_code=409, detail="Interview summary is not ready yet")

    return InterviewSummaryResponse(
        interview_id=interview.id,
        topic=interview.topic,
        summary=interview.summary,
        analysis=interview.analysis,
        exchanges=interview.exchanges,
        created_at=interview.created_at,
        completed_at=interview.completed_at,
    )


@router.get("/{interview_id}", response_model=Interview)
async def get_interview(
    interview_id: str,
    service: InterviewService = Depends(get_interview_service),
) -> Interview:
    interview = await service.get_interview(interview_id)
    if interview is None:
        raise HTTPException(status_code=404, detail=f"Interview {interview_id} not found")
    return interview


@router.get("", response_model=list[InterviewListItem])
async def list_interviews(
    service: InterviewService = Depends(get_interview_service),
) -> list[InterviewListItem]:
    interviews = service.list_interviews()
    return [
        InterviewListItem(
            id=iv.id,
            topic=iv.topic,
            status=iv.status,
            question_count=len(iv.exchanges),
            sentiment=iv.analysis.sentiment.label if iv.analysis else None,
            created_at=iv.created_at,
            completed_at=iv.completed_at,
        )
        for iv in interviews
    ]
