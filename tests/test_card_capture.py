"""Phase 4 — capture: optimistic save (URL→article, text→note) and the poll
fragment that swaps in the enriched card and stops polling. API mocked.
"""

import json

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
    respx.post(f"{API_BASE}/v1/auth/signin").mock(
        return_value=httpx.Response(200, json={"token": "jwt"})
    )
    c = TestClient(create_app())
    c.post("/login", data={"email": "a@b.com", "password": "pw"}, follow_redirects=False)
    return c


@respx.mock
def test_save_url_creates_article_and_renders_it():
    sent = {}

    def _create(request):
        sent.update(json.loads(request.content.decode()))
        return httpx.Response(200, json=_card(id="new1", type="article",
                                              url="https://x.com", enrichment_status="pending"))

    respx.post(f"{API_BASE}/v1/cards/").mock(side_effect=_create)
    respx.get(f"{API_BASE}/v1/cards/").mock(
        return_value=httpx.Response(200, json={
            "cards": [_card(id="new1", type="article", url="https://x.com",
                            enrichment_status="pending")],
            "total": 1,
        })
    )
    r = _authed().post("/cards", data={"capture": "https://x.com"})
    assert r.status_code == 200
    assert sent["type"] == "article" and sent["url"] == "https://x.com"
    assert 'id="card-new1"' in r.text
    assert 'hx-trigger="every 2s"' in r.text  # pending card polls


@respx.mock
def test_save_text_creates_note():
    sent = {}

    def _create(request):
        sent.update(json.loads(request.content.decode()))
        return httpx.Response(200, json=_card(id="n1", type="note", content="remember milk"))

    respx.post(f"{API_BASE}/v1/cards/").mock(side_effect=_create)
    respx.get(f"{API_BASE}/v1/cards/").mock(
        return_value=httpx.Response(200, json={"cards": [_card(id="n1", content="remember milk")], "total": 1})
    )
    r = _authed().post("/cards", data={"capture": "remember milk"})
    assert sent["type"] == "note" and sent["content"] == "remember milk"
    assert "remember milk" in r.text


@respx.mock
def test_poll_returns_enriched_card_and_stops_polling():
    respx.get(f"{API_BASE}/v1/cards/c1").mock(
        return_value=httpx.Response(200, json=_card(
            id="c1", type="article", title="Enriched Title",
            url="https://x.com", enrichment_status="done",
        ))
    )
    r = _authed().get("/cards/c1/poll?view=active")
    assert r.status_code == 200
    assert "Enriched Title" in r.text
    # No longer pending → no poll trigger on the swapped node.
    assert "every 2s" not in r.text


@respx.mock
def test_poll_keeps_polling_while_pending():
    respx.get(f"{API_BASE}/v1/cards/c1").mock(
        return_value=httpx.Response(200, json=_card(id="c1", type="article",
                                                    url="https://x.com", enrichment_status="pending"))
    )
    r = _authed().get("/cards/c1/poll?view=active")
    assert 'hx-trigger="every 2s"' in r.text


@respx.mock
def test_poll_on_missing_card_stops():
    respx.get(f"{API_BASE}/v1/cards/gone").mock(
        return_value=httpx.Response(404, json={"error": "not found"})
    )
    r = _authed().get("/cards/gone/poll")
    assert r.status_code == 200
    assert "every 2s" not in r.text  # empty node, polling halts
