"""Thin async HTTP client for the Dossier feedback API."""
import httpx
import logging

logger = logging.getLogger(__name__)


class DossierClient:
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    async def get_summary(self, since: str, until: str | None = None) -> tuple[str, int]:
        """Fetch a feedback summary from the Dossier API.

        Args:
            since: Start date in YYYY-MM-DD format.
            until: Optional end date in YYYY-MM-DD format.

        Returns:
            Tuple of (summary_text, feedback_count).
        """
        params: dict[str, str] = {"since": since}
        if until:
            params["until"] = until

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/v1/feedback/summary",
                params=params,
                headers={"X-API-Key": self.api_key},
                timeout=30.0,
            )
            response.raise_for_status()

        data = response.json()
        return data["summary"], data["feedback_count"]
