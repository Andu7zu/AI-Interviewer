from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.routes.interviews import router as interviews_router
from app.api.routes.topics import router as topics_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.transcripts_dir.mkdir(parents=True, exist_ok=True)
    settings.summaries_dir.mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(interviews_router, prefix="/api/interviews", tags=["interviews"])
app.include_router(topics_router, prefix="/api/topics", tags=["topics"])


@app.get("/api/health")
async def health():
    return {"status": "ok"}
