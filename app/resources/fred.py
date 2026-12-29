"""FRED resource: St. Louis Fed economic data series search."""

from __future__ import annotations

from app.resources.n8n_source import N8nSourceResource


class FredResource(N8nSourceResource):
    name = "fred"

    async def search(self, params: dict) -> list[dict]:
        data = await self._search_source(
            {"query": params["query"], "limit": params.get("limit", 10)}
        )
        return [
            {
                "title": s.get("title"),
                "url": f"https://fred.stlouisfed.org/series/{s.get('id')}",
                "date": s.get("last_updated"),
                "snippet": f"{s.get('frequency')} · {s.get('units')}",
                "source": "fred",
            }
            for s in data.get("seriess", [])
        ]
