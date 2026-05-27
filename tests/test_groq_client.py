import pytest

from src.llm.client import GroqClient


class TestGroqClient:
    def test_missing_api_key_raises(self, monkeypatch):
        monkeypatch.setenv("GROQ_API_KEY", "")
        from src.config import Settings

        test_settings = Settings(groq_api_key="")
        monkeypatch.setattr("src.llm.client.settings", test_settings)
        with pytest.raises(ValueError, match="GROQ_API_KEY"):
            GroqClient(api_key="")
