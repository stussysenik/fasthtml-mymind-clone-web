"""Phase 6 — search: results render from the API; an empty query restores the
active wall (no blank-term API call). API mocked.
"""

import httpx
import respx
from starlette.testclient import TestClient

from app.main import create_app
from tests.conftest import API_BASE


def _card(**over):
    base = {
        "id": "c1", "user_id": "u1", "type": "note", "tags": [], "metadata": {},
        "created_at": "2026-01-01T00:00:00Z", "updated_at": "2026-01-01T00:00:00Z",
    }
    base.update(over)
    return base


def _authed() -> TestClient:
    respx.post(f"{API_BASE}/v1/auth/signin").mock(return_value=httpx.Response(200, json={"token": "jwt"}))
    c = TestClient(create_app())
    c.post("/login", data={"email": "a@b.com", "password": "pw"}, follow_redirects=False)
    return c


@respx.mock
def test_search_renders_results():
    route = respx.get(f"{API_BASE}/v1/search/").mock(
        return_value=httpx.Response(200, json={"cards": [_card(id="s1", content="surreal notes")]})
    )
    r = _authed().get("/search?q=surreal")
    assert r.status_code == 200
    assert "surreal notes" in r.text
    assert route.calls.last.request.url.params["q"] == "surreal"
    assert "1 result for" in r.text


@respx.mock
def test_empty_query_restores_wall_without_search_call():
    search_route = respx.get(f"{API_BASE}/v1/search/").mock(return_value=httpx.Response(200, json={"cards": []}))
    list_route = respx.get(f"{API_BASE}/v1/cards/").mock(
        return_value=httpx.Response(200, json={"cards": [_card(id="a1", content="active card")], "total": 1})
    )
    r = _authed().get("/search?q=")
    assert r.status_code == 200
    assert "active card" in r.text
    assert not search_route.called      # never called with a blank term
    assert list_route.called


@respx.mock
def test_whitespace_query_treated_as_empty():
    respx.get(f"{API_BASE}/v1/search/").mock(return_value=httpx.Response(200, json={"cards": []}))
    list_route = respx.get(f"{API_BASE}/v1/cards/").mock(
        return_value=httpx.Response(200, json={"cards": [], "total": 0})
    )
    r = _authed().get("/search?q=%20%20")
    assert r.status_code == 200 and list_route.called
