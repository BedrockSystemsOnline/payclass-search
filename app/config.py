"""Configuration, read only from environment variables set in Coolify."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache


def _get(name: str) -> str | None:
    value = os.environ.get(name)
    return value if value else None


@dataclass(frozen=True)
class Settings:
    api_key: str | None
    searxng_url: str | None
    fred_api_key: str | None
    redis_url: str | None
    default_deadline_s: float
    max_deadline_s: float
    resource_concurrency: int
    cache_ttl_s: int
    breaker_threshold: int
    breaker_cooldown_s: float
    n8n_rank_url: str | None = None
    n8n_intake_url: str | None = None

    @property
    def n8n_sources_url(self) -> str | None:
        """The court and SEC webhook sits beside the intake webhook on the same n8n."""
        if not self.n8n_intake_url:
            return None
        return self.n8n_intake_url.rsplit("/", 1)[0] + "/search-courts-and-sec-filings"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings(
        api_key=_get("SEARCH_MANAGER_API_KEY"),
        searxng_url=_get("SEARXNG_URL"),
        fred_api_key=_get("FRED_API_KEY"),
        redis_url=_get("REDIS_URL"),
        default_deadline_s=float(os.environ.get("DEFAULT_DEADLINE_SECONDS", "15")),
        max_deadline_s=float(os.environ.get("MAX_DEADLINE_SECONDS", "60")),
        resource_concurrency=int(os.environ.get("RESOURCE_CONCURRENCY", "4")),
        cache_ttl_s=int(os.environ.get("CACHE_TTL_SECONDS", "900")),
        breaker_threshold=int(os.environ.get("BREAKER_THRESHOLD", "3")),
        breaker_cooldown_s=float(os.environ.get("BREAKER_COOLDOWN_SECONDS", "60")),
        n8n_rank_url=_get("N8N_RANK_WEBHOOK_URL"),
        n8n_intake_url=_get("N8N_INTAKE_WEBHOOK_URL"),
    )
