import pytest
from app.services.analysis_service import AnalysisService
from app.models.enums import Sentiment


@pytest.fixture
def analysis():
    return AnalysisService()


@pytest.mark.asyncio
async def test_analyze_positive_text(analysis):
    result = await analysis.analyze("I absolutely love using AI tools, they are amazing and wonderful!")
    assert result.sentiment.label == Sentiment.POSITIVE
    assert result.sentiment.score > 0.5


@pytest.mark.asyncio
async def test_analyze_negative_text(analysis):
    result = await analysis.analyze("This is terrible and frustrating. I hate how unreliable it is.")
    assert result.sentiment.label == Sentiment.NEGATIVE


@pytest.mark.asyncio
async def test_keywords_extracted(analysis):
    text = "Machine learning and artificial intelligence are transforming healthcare diagnostics."
    result = await analysis.analyze(text)
    assert len(result.keywords) > 0


@pytest.mark.asyncio
async def test_themes_derived(analysis):
    text = "Cloud computing, data analytics, and cybersecurity are top priorities for enterprises."
    result = await analysis.analyze(text)
    assert len(result.themes) > 0
