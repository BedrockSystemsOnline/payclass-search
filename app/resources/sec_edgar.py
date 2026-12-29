"""SEC EDGAR full-text search: public filings and Form D private offerings."""

from __future__ import annotations

from app.resources.n8n_source import N8nSourceResource


class SecEdgarResource(N8nSourceResource):
    name = "sec_edgar"

    async def search(self, params: dict) -> list[dict]:
        data = await self._search_source(
            {"query": params["query"], "forms": params.get("forms") or []}
        )
        limit = params.get("limit", 10)
        items = []
        for hit in data.get("hits", {}).get("hits", [])[:limit]:
            src = hit.get("_source", {})
            names = ", ".join(src.get("display_names", []))
            ciks = src.get("ciks", [])
            accession = src.get("adsh", "")
            url = None
            if ciks and accession:
                url = (
                    f"https://www.sec.gov/Archives/edgar/data/{int(ciks[0])}/"
                    f"{accession.replace('-', '')}/{accession}-index.htm"
                )
            items.append(
                {
                    "title": f"{src.get('form')} · {names}",
                    "url": url,
                    "date": src.get("file_date"),
                    "snippet": None,
                    "source": "sec_edgar",
                }
            )
        return items
