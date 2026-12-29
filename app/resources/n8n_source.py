"""Base class for sources that n8n searches for this service.

The n8n workflow "Search Courts, SEC Filings and Economic Data" holds the login for each source as
an n8n credential. It returns the source's own answer and status code unchanged.
"""

from __future__ import annotations

from typing import Any

import httpx

from app.rank import RANK_HEADER
from app.resources.base import Resource


class N8nSourceResource(Resource):
    timeout_s = 15.0

    def __init__(self, client: httpx.AsyncClient, webhook_url: str, api_key: str):
        super().__init__(client)
        self.webhook_url = webhook_url
        self.api_key = api_key

    async def _search_source(self, params: dict) -> Any:
        return await self._request_json(
            "POST",
            self.webhook_url,
            json={"source": self.name, "params": params},
            headers={RANK_HEADER: self.api_key},
        )
