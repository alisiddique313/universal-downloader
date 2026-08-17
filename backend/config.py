"""
Centralized configuration loaded from environment variables / .env file.
"""
import os

from dotenv import load_dotenv

load_dotenv()


def _int_env(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


class Settings:
    BACKEND_HOST: str = os.getenv("BACKEND_HOST", "0.0.0.0")
    BACKEND_PORT: int = _int_env("BACKEND_PORT", 8000)

    MAX_DOWNLOAD_SIZE_MB: int = _int_env("MAX_DOWNLOAD_SIZE_MB", 500)
    MAX_CONCURRENT_JOBS: int = _int_env("MAX_CONCURRENT_JOBS", 3)
    JOB_EXPIRATION_MINUTES: int = _int_env("JOB_EXPIRATION_MINUTES", 30)
    MAX_JOB_PROCESSING_SECONDS: int = _int_env("MAX_JOB_PROCESSING_SECONDS", 900)

    TEMP_DIR: str = os.getenv("TEMP_DIR", "./temp")
    DOWNLOAD_DIR: str = os.getenv("DOWNLOAD_DIR", "./downloads")

    CORS_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
        if origin.strip()
    ]


settings = Settings()

os.makedirs(settings.TEMP_DIR, exist_ok=True)
os.makedirs(settings.DOWNLOAD_DIR, exist_ok=True)
