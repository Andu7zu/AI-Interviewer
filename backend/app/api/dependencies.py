from app.services.interview_service import InterviewService
from app.services.llm_service import get_llm_service
from app.services.storage_service import StorageService
from app.services.analysis_service import AnalysisService

_storage = StorageService()
_llm = get_llm_service()
_analysis = AnalysisService(llm_service=_llm)
_interview = InterviewService(llm_service=_llm, storage_service=_storage, analysis_service=_analysis)


def get_interview_service() -> InterviewService:
    return _interview

