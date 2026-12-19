import httpx

from app.services.constants import AI_CATEGORIZE_PATH


class AIClient:
    """HTTP client for the AI service."""

    def __init__(self, base_url: str, timeout: float):
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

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

