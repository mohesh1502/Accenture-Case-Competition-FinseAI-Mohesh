import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import List

# Find .env — check backend/ first, then project root
_here = Path(__file__).resolve().parent.parent  # backend/
_env_candidates = [_here / ".env", _here.parent / ".env"]
_env_file = next((p for p in _env_candidates if p.exists()), ".env")


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://postgres@localhost:5433/businessintelligence"
    SYNC_DATABASE_URL: str = "postgresql+psycopg2://postgres@localhost:5433/businessintelligence"
    DUCKDB_PATH: str = "./data/duckdb/analytics.duckdb"

    JWT_SECRET_KEY: str = "dev-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    GOOGLE_API_KEY: str = ""

    APP_ENV: str = "development"
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    class Config:
        env_file = str(_env_file)
        env_file_encoding = "utf-8"


settings = Settings()
