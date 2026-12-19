import os

AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://localhost:8100")
AI_SERVICE_TIMEOUT = float(os.getenv("AI_SERVICE_TIMEOUT", "60"))
