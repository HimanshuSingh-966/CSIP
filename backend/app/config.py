from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    model_path: str = str(PROJECT_ROOT / "models" / "crop_classifier.joblib")
    model_metadata_path: str = str(PROJECT_ROOT / "models" / "metadata.json")
    hf_model_repo: str = "HimanshuSingh-966/CSIF-model"
    fertilizer_rules_path: str = str(PROJECT_ROOT / "data" / "fertilizer_rules.json")
    crop_knowledge_path: str = str(PROJECT_ROOT / "data" / "crop_knowledge.json")

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
