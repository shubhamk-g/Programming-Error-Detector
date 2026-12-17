"""Application configuration loaded from environment variables."""

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    """Central configuration for Code Error Detector & Correction Assistant."""

    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "dev-local-secret-change-in-prod")
    HOST = os.environ.get("FLASK_HOST", "127.0.0.1")
    PORT = int(os.environ.get("FLASK_PORT", "5000"))
    DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"

    # Database
    DATABASE_PATH = Path(
        os.environ.get("DATABASE_PATH", str(BASE_DIR / "db" / "codefix_history.db"))
    )

    # Sandbox Execution Limits
    EXEC_TIMEOUT_SECONDS = float(os.environ.get("EXEC_TIMEOUT_SECONDS", "5.0"))
    COMPILE_TIMEOUT_SECONDS = float(os.environ.get("COMPILE_TIMEOUT_SECONDS", "10.0"))
    MAX_MEMORY_MB = int(os.environ.get("MAX_MEMORY_MB", "192"))
    MAX_OUTPUT_BYTES = int(os.environ.get("MAX_OUTPUT_BYTES", "65536"))
    MAX_CODE_LENGTH = int(os.environ.get("MAX_CODE_LENGTH", "50000"))

    # Optional AI API Keys (read securely from environment; never hardcoded)
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash").strip()

    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "").strip()
    OPENAI_BASE_URL = os.environ.get(
        "OPENAI_BASE_URL", "https://api.openai.com/v1"
    ).strip()
    OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini").strip()

    SUPPORTED_LANGUAGES = ("python", "c", "cpp", "java", "javascript")
