import json
from pathlib import Path

from app.config import settings
from app.models.schemas import Interview


class StorageService:
    def __init__(
        self,
        transcripts_dir: Path | None = None,
        summaries_dir: Path | None = None,
    ):
        self._transcripts_dir = transcripts_dir or settings.transcripts_dir
        self._summaries_dir = summaries_dir or settings.summaries_dir
        self._transcripts_dir.mkdir(parents=True, exist_ok=True)
        self._summaries_dir.mkdir(parents=True, exist_ok=True)

    # ── Transcript persistence ──

    def save_interview(self, interview: Interview) -> None:
        path = self._transcripts_dir / f"{interview.id}.json"
        path.write_text(
            interview.model_dump_json(indent=2),
            encoding="utf-8",
        )

    def load_interview(self, interview_id: str) -> Interview | None:
        path = self._transcripts_dir / f"{interview_id}.json"
        if not path.exists():
            return None
        raw = json.loads(path.read_text(encoding="utf-8"))
        return Interview.model_validate(raw)

    def list_interviews(self) -> list[Interview]:
        interviews: list[Interview] = []
        for path in sorted(
            self._transcripts_dir.glob("*.json"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        ):
            raw = json.loads(path.read_text(encoding="utf-8"))
            interviews.append(Interview.model_validate(raw))
        return interviews

    def delete_interview(self, interview_id: str) -> bool:
        path = self._transcripts_dir / f"{interview_id}.json"
        if path.exists():
            path.unlink()
            summary_path = self._summaries_dir / f"{interview_id}.json"
            if summary_path.exists():
                summary_path.unlink()
            return True
        return False

    # ── Summary persistence ──

    def save_summary(self, interview_id: str, summary_data: dict) -> None:
        path = self._summaries_dir / f"{interview_id}.json"
        path.write_text(
            json.dumps(summary_data, indent=2, default=str),
            encoding="utf-8",
        )

    def load_summary(self, interview_id: str) -> dict | None:
        path = self._summaries_dir / f"{interview_id}.json"
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))
