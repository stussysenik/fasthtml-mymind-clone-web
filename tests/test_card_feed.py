"""Phase 3 — the wall: renders cards from the seam, type-aware, sparse-safe,
empty state, and query-param view switching. API mocked with respx.
"""

import httpx
import pytest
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


def _authed_client() -> TestClient:
    respx.post(f"{API_BASE}/v1/auth/signin").mock(
        return_value=httpx.Response(200, json={"token": "jwt"})
    )
    c = TestClient(create_app())
    c.post("/login", data={"email": "a@b.com", "password": "pw"})
    return c


@respx.mock
def test_wall_renders_cards():
    respx.get(f"{API_BASE}/v1/cards/").mock(
        return_value=httpx.Response(200, json={
            "cards": [
                _card(id="n1", type="note", content="a thought"),
                _card(id="i1", type="image", image_url="https://x.com/p.jpg", title="A photo"),
            ],
            "total": 2,
        })
    )
    c = _authed_client()
    r = c.get("/")
    assert r.status_code == 200
    assert "a thought" in r.text
    assert "https://x.com/p.jpg" in r.text  # image-forward card
    assert 'id="card-n1"' in r.text and 'id="card-i1"' in r.text
    assert "2 cards" in r.text


@respx.mock
def test_sparse_card_renders_without_error():
    # A freshly-created, unenriched URL card: no title, no content.
    respx.get(f"{API_BASE}/v1/cards/").mock(
        return_value=httpx.Response(200, json={
            "cards": [_card(id="p1", type="article", url="https://news.site/post",
                            enrichment_status="pending")],
            "total": 1,
        })
    )
    r = _authed_client().get("/")
    assert r.status_code == 200
    assert "news.site" in r.text          # falls back to the link
    assert "Enriching" in r.text          # pending indicator
    assert 'hx-trigger="every 2s"' in r.text  # polling armed


@respx.mock
def test_empty_state():
    respx.get(f"{API_BASE}/v1/cards/").mock(
        return_value=httpx.Response(200, json={"cards": [], "total": 0})
    )
    r = _authed_client().get("/")
    assert "Your mind is clear" in r.text


@respx.mock
def test_view_switch_calls_correct_api_view():
    route = respx.get(f"{API_BASE}/v1/cards/").mock(
        return_value=httpx.Response(200, json={"cards": [], "total": 0})
    )
    c = _authed_client()
    c.get("/?view=archived")
    assert route.calls.last.request.url.params["view"] == "archived"
    c.get("/?view=trash")
    # UI "trash" maps to API "deleted".
    assert route.calls.last.request.url.params["view"] == "deleted"


@respx.mock
def test_unknown_view_defaults_to_active():
    route = respx.get(f"{API_BASE}/v1/cards/").mock(
        return_value=httpx.Response(200, json={"cards": [], "total": 0})
    )
    _authed_client().get("/?view=bogus")
    assert route.calls.last.request.url.params["view"] == "active"
