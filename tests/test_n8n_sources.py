import asyncio

import pytest

from app.config import Settings
from app.resources.base import ResourceError
from app.resources.courtlistener import CourtListenerResource
from app.resources.fred import FredResource
from app.resources.sec_edgar import SecEdgarResource


class FakeResponse:
    def __init__(self, status_code, data):
        self.status_code = status_code
        self._data = data

    def json(self):
        return self._data


class FakeClient:
    def __init__(self, status_code, data):
        self.response = FakeResponse(status_code, data)
        self.calls = []

    async def request(self, method, url, **kwargs):
        self.calls.append((method, url, kwargs))
        return self.response


def search(cls, client, params):
    return asyncio.run(cls(client, "https://n8n.test/webhook/x", "k").search(params))


def test_court_search_goes_through_n8n():
    client = FakeClient(200, {"results": [{"caseName": "A v. B", "absolute_url": "/docket/1/"}]})
    items = search(CourtListenerResource, client, {"party_name": "Acme", "court": None})
    method, url, kwargs = client.calls[0]
    assert (method, url) == ("POST", "https://n8n.test/webhook/x")
    assert kwargs["headers"] == {"X-Search-Key": "k"}
    assert kwargs["json"] == {
        "source": "courtlistener",
        "params": {"party_name": "Acme", "court": None},
    }
    assert items[0]["url"] == "https://www.courtlistener.com/docket/1/"


def test_filing_search_goes_through_n8n():
    src = {"form": "D", "display_names": ["Acme"], "ciks": ["0000123"], "adsh": "1-2-3"}
    client = FakeClient(200, {"hits": {"hits": [{"_source": src}]}})
    items = search(SecEdgarResource, client, {"query": "Acme", "forms": ["D"]})
    assert client.calls[0][2]["json"]["source"] == "sec_edgar"
    assert items[0]["url"] == "https://www.sec.gov/Archives/edgar/data/123/123/1-2-3-index.htm"


def test_economic_search_goes_through_n8n():
    client = FakeClient(200, {"seriess": [{"id": "GDP", "title": "Gross Domestic Product"}]})
    items = search(FredResource, client, {"query": "gdp", "limit": 5})
    assert client.calls[0][2]["json"] == {"source": "fred", "params": {"query": "gdp", "limit": 5}}
    assert items[0]["url"] == "https://fred.stlouisfed.org/series/GDP"


@pytest.mark.parametrize("status,retryable", [(401, False), (429, False), (502, True)])
def test_source_status_codes_pass_through(status, retryable):
    with pytest.raises(ResourceError) as exc:
        search(CourtListenerResource, FakeClient(status, {}), {"party_name": "Acme"})
    assert exc.value.retryable is retryable


def test_sources_webhook_sits_beside_intake():
    base = dict.fromkeys(Settings.__dataclass_fields__)
    settings = Settings(**{**base, "n8n_intake_url": "https://n8n.test/webhook/search-intake"})
    assert settings.n8n_sources_url == "https://n8n.test/webhook/search-courts-filings-and-economic-data"
    assert Settings(**base).n8n_sources_url is None
