from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "AI Interviewer"
    debug: bool = True

    llm_provider: str = "placeholder"  # placeholder | groq | openai | anthropic | huggingface
    llm_api_key: str = ""
    llm_model: str = ""

    data_dir: Path = Path(__file__).resolve().parent.parent / "data"
    transcripts_dir: Path = data_dir / "transcripts"
    summaries_dir: Path = data_dir / "summaries"

    min_questions: int = 3
    max_questions: int = 5

    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
