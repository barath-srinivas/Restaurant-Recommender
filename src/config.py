from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    hf_dataset_id: str = "ManikaSaini/zomato-restaurant-recommendation"
    data_cache_dir: Path = Path("data")
    restaurants_parquet: str = "restaurants.parquet"
    # Zomato HF data has ~20% rows without parseable ratings (e.g. "NEW")
    max_drop_rate: float = 0.25
    max_candidates: int = 30

    # Phase P4 — Groq only (not OpenAI)
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    default_top_k: int = 5
    llm_temperature: float = 0.3
    llm_timeout_seconds: int = 60

    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    # Regex for preview deploys, e.g. https://.*\.vercel\.app
    cors_origin_regex: str = ""
    # Run HF ingest on startup when parquet is missing (Railway first deploy)
    auto_ingest_if_missing: bool = False

    @property
    def parquet_path(self) -> Path:
        return self.data_cache_dir / self.restaurants_parquet

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def cors_origin_regex_pattern(self) -> str | None:
        pattern = self.cors_origin_regex.strip()
        return pattern or None


settings = Settings()
