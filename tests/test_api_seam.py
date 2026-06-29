"""Phase 1 — the API seam against a mocked transport.

Verifies the three things the seam owns: Bearer header injection, query/body
mapping onto the contract, and non-2xx → typed ApiError.
"""

import httpx
import pytest
import respx

from app import api
from tests.conftest import API_BASE

TOKEN = "jwt-abc123"


def _card(**over):
    base = {
        "id": "c1",
        "user_id": "u1",
        "type": "note",
        "tags": [],
        "metadata": {},
        "created_at": "2026-01-01T00:00:00Z",
        "updated_at": "2026-01-01T00:00:00Z",
        "enrichment_status": "pending",
    }
    base.update(over)
    return base


@respx.mock
async def test_signin_returns_token_and_no_auth_header():
    route = respx.post(f"{API_BASE}/v1/auth/signin").mock(
        return_value=httpx.Response(200, json={"token": "minted-jwt"})
    )
    token = await api.auth_signin("a@b.com", "pw")
    assert token == "minted-jwt"
    # Auth routes are the only unauthenticated ones — no Bearer should be sent.
    assert "authorization" not in route.calls.last.request.headers
    sent = route.calls.last.request.content.decode()
    assert "a@b.com" in sent


@respx.mock
async def test_signin_401_maps_to_apierror():
    respx.post(f"{API_BASE}/v1/auth/signin").mock(
        return_value=httpx.Response(401, json={"error": "invalid credentials"})
    )
    with pytest.raises(api.ApiError) as ei:
        await api.auth_signin("a@b.com", "wrong")
    assert ei.value.status == 401
    assert "invalid credentials" in ei.value.message


@respx.mock
async def test_signup_409_maps_to_apierror():
    respx.post(f"{API_BASE}/v1/auth/signup").mock(
        return_value=httpx.Response(409, json={"error": "could not sign up"})
    )
    with pytest.raises(api.ApiError) as ei:
        await api.auth_signup("dup@b.com", "pw")
    assert ei.value.status == 409


@respx.mock
async def test_cards_list_injects_bearer_and_maps_query():
    route = respx.get(f"{API_BASE}/v1/cards/").mock(
        return_value=httpx.Response(200, json={"cards": [_card(), _card(id="c2")], "total": 2})
    )
    out = await api.cards_list(TOKEN, view="archived", limit=10, offset=5)
    assert out["total"] == 2
    assert len(out["cards"]) == 2
    req = route.calls.last.request
    assert req.headers["authorization"] == f"Bearer {TOKEN}"
    assert req.url.params["view"] == "archived"
    assert req.url.params["limit"] == "10"
    assert req.url.params["offset"] == "5"


@respx.mock
async def test_card_create_sends_only_present_fields():
    captured = {}

    def _capture(request):
        import json

        captured.update(json.loads(request.content.decode()))
        return httpx.Response(200, json=_card(type="article", url="https://x.com"))

    respx.post(f"{API_BASE}/v1/cards/").mock(side_effect=_capture)
    card = await api.card_create(TOKEN, type="article", url="https://x.com")
    assert card["type"] == "article"
    assert captured["type"] == "article"
    assert captured["url"] == "https://x.com"
    # Absent optional fields must not be sent (Surreal option<> rejects explicit null).
    assert "title" not in captured
    assert "content" not in captured


@respx.mock
async def test_card_get_404_maps_to_apierror():
    respx.get(f"{API_BASE}/v1/cards/missing").mock(
        return_value=httpx.Response(404, json={"error": "not found"})
    )
    with pytest.raises(api.ApiError) as ei:
        await api.card_get(TOKEN, "missing")
    assert ei.value.status == 404


@respx.mock
async def test_lifecycle_actions_hit_correct_endpoints():
    archive = respx.post(f"{API_BASE}/v1/cards/c1/archive").mock(
        return_value=httpx.Response(200, json={"ok": True})
    )
    restore = respx.post(f"{API_BASE}/v1/cards/c1/restore").mock(
        return_value=httpx.Response(200, json={"ok": True})
    )
    delete = respx.delete(f"{API_BASE}/v1/cards/c1").mock(
        return_value=httpx.Response(200, json={"ok": True})
    )
    await api.card_archive(TOKEN, "c1")
    await api.card_restore(TOKEN, "c1")
    await api.card_delete(TOKEN, "c1")
    assert archive.called and restore.called and delete.called
    assert archive.calls.last.request.headers["authorization"] == f"Bearer {TOKEN}"


@respx.mock
async def test_search_returns_cards_list():
    route = respx.get(f"{API_BASE}/v1/search/").mock(
        return_value=httpx.Response(200, json={"cards": [_card(title="hit")]})
    )
    cards = await api.search(TOKEN, "hit")
    assert len(cards) == 1 and cards[0]["title"] == "hit"
    assert route.calls.last.request.url.params["q"] == "hit"


@respx.mock
async def test_graph_returns_nodes_and_edges():
    respx.get(f"{API_BASE}/v1/graph/").mock(
        return_value=httpx.Response(
            200,
            json={
                "nodes": [{"id": "c1", "title": "A", "type": "note"}],
                "edges": [{"in": "c1", "out": "c2", "weight": 1.0}],
            },
        )
    )
    g = await api.graph_get(TOKEN)
    assert g["nodes"][0]["id"] == "c1"
    assert g["edges"][0]["weight"] == 1.0


@respx.mock
async def test_server_error_maps_to_apierror():
    respx.get(f"{API_BASE}/v1/cards/").mock(return_value=httpx.Response(500, text="boom"))
    with pytest.raises(api.ApiError) as ei:
        await api.cards_list(TOKEN)
    assert ei.value.status == 500
