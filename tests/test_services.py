from unittest.mock import MagicMock, patch

from pydantic import BaseModel, SecretStr

from app.config import settings
from app.services.llm_service import LLMService
from app.services.search_service import SearchService


def test_search_service(monkeypatch):

    monkeypatch.setattr(
        settings,
        "tavily_api_key",
        SecretStr("test-key"),
    )

    with patch("app.services.search_service.TavilyClient") as mock_client:

        mock_client.return_value.search.return_value = {
            "results": [
                {
                    "title": "AI Research Example",
                    "url": "https://example.com/research",
                    "content": "AI supports research automation.",
                    "score": 0.95,
                }
            ]
        }

        service = SearchService()

        results = service.search("AI research")

        assert len(results) == 1
        assert results[0].title == "AI Research Example"
        assert results[0].score == 0.95


def test_llm_text_generation(monkeypatch):

    monkeypatch.setattr(
        settings,
        "gemini_api_key",
        SecretStr("test-key"),
    )

    monkeypatch.setattr(
        settings,
        "gemini_model",
        "test-model",
    )

    with patch("app.services.llm_service.genai.Client") as mock_client:

        response = MagicMock()
        response.text = "Generated research summary."

        mock_client.return_value.models.generate_content.return_value = response

        with LLMService() as llm:
            result = llm.generate_text("Summarize the research.")

        assert result == "Generated research summary."


def test_structured_generation(monkeypatch):

    class TestPlan(BaseModel):
        topic: str
        tasks: list[str]

    monkeypatch.setattr(
        settings,
        "gemini_api_key",
        SecretStr("test-key"),
    )

    monkeypatch.setattr(
        settings,
        "gemini_model",
        "test-model",
    )

    with patch("app.services.llm_service.genai.Client") as mock_client:

        response = MagicMock()
        response.text = '{"topic": "AI", "tasks": ["Research AI"]}'

        mock_client.return_value.models.generate_content.return_value = response

        with LLMService() as llm:
            result = llm.generate_structured(
                prompt="Create a research plan.",
                response_schema=TestPlan,
            )

        assert result.topic == "AI"
        assert result.tasks == ["Research AI"]
