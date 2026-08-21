"""
Application configuration.

All secrets are read from environment variables so nothing sensitive is
hardcoded. Copy backend/.env.example to backend/.env and fill in real
values before running in production.
"""
import os
from datetime import timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    # Secret used to sign JWTs. MUST be overridden in production via env var.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

    # SQLite file lives in backend/instance/ (gitignored).
    DATABASE_PATH = os.environ.get(
        "DATABASE_PATH", os.path.join(BASE_DIR, "instance", "halftone.db")
    )

    JWT_ALGORITHM = "HS256"
    JWT_EXPIRES = timedelta(days=7)
    JWT_COOKIE_NAME = "halftone_session"

    # Set to True behind HTTPS in production (requires a real TLS cert).
    COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "false").lower() == "true"

    ENV = os.environ.get("FLASK_ENV", "development")
    DEBUG = ENV == "development"

    # Pagination defaults
    DEFAULT_PAGE_SIZE = 9
    MAX_PAGE_SIZE = 50

    # Simple in-memory rate limits (window seconds, max requests)
    RATE_LIMIT_LOGIN = (60, 8)      # 8 attempts / minute / IP
    RATE_LIMIT_CONTACT = (60, 5)    # 5 submissions / minute / IP
    RATE_LIMIT_REGISTER = (60, 5)   # 5 signups / minute / IP
