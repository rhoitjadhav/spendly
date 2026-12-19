import os

import httpx

from app.services.constants import (
    AI_CATEGORIZE_PATH,
    DEFAULT_AI_SERVICE_TIMEOUT,
    DEFAULT_AI_SERVICE_URL,
)


class AIClient:
    """HTTP client for the AI service."""

    def __init__(self, base_url: str, timeout: float):
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    @classmethod
    def from_env(cls) -> "AIClient":
        return cls(
            base_url=os.environ.get("AI_SERVICE_URL", DEFAULT_AI_SERVICE_URL),
            timeout=float(
                os.environ.get("AI_SERVICE_TIMEOUT", DEFAULT_AI_SERVICE_TIMEOUT)
            ),
        )

    async def categorize_batch(
        self, transactions: list[tuple[str, str | None]]
    ) -> list[str]:
        payload = {
            "transactions": [
                {"description": desc, "note": note} for desc, note in transactions
            ]
        }
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            response = await client.post(
                f"{self._base_url}{AI_CATEGORIZE_PATH}", json=payload
            )
            response.raise_for_status()
            return response.json()["categories"]


ai_client = AIClient.from_env()
