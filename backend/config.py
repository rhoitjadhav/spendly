"""Environment-driven configuration, read once at import time."""

import os

DATABASE_URL = os.environ["DATABASE_URL"]

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://localhost:8100")
AI_SERVICE_TIMEOUT = float(os.getenv("AI_SERVICE_TIMEOUT", "60"))

CORS_ORIGINS = [
    origin for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if origin
]
