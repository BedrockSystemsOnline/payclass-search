"""CourtListener resource: free RECAP archive of federal dockets, including bankruptcy."""

from __future__ import annotations

from app.resources.n8n_source import N8nSourceResource


class CourtListenerResource(N8nSourceResource):
    name = "courtlistener"

    async def search(self, params: dict) -> list[dict]:
        data = await self._search_source(
            {"party_name": params["party_name"], "court": params.get("court")}
        )
        limit = params.get("limit", 10)
        items = []
        for r in data.get("results", [])[:limit]:
            path = r.get("absolute_url") or ""
            items.append(
                {
                    "title": r.get("caseName"),
                    "url": f"https://www.courtlistener.com{path}" if path else None,
                    "date": r.get("dateFiled"),
                    "snippet": f"Docket {r.get('docketNumber')} · {r.get('court')}",
                    "source": "courtlistener",
                }
            )
        return items
