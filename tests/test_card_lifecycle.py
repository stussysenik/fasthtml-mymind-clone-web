"""Phase 5 — lifecycle: archive / restore / soft-delete map to the right API
endpoints, remove the card from the current view on success (outerHTML→empty),
and keep it in place on error. API mocked.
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
def test_archive_calls_endpoint_and_removes_card():
    route = respx.post(f"{API_BASE}/v1/cards/c1/archive").mock(
        return_value=httpx.Response(200, json={"ok": True})
    )
    r = _authed().post("/cards/c1/archive?view=active")
    assert r.status_code == 200
    assert route.called
    assert "card-c1" not in r.text  # removed from active view


@respx.mock
def test_restore_calls_endpoint():
    route = respx.post(f"{API_BASE}/v1/cards/c1/restore").mock(
        return_value=httpx.Response(200, json={"ok": True})
    )
    r = _authed().post("/cards/c1/restore?view=archived")
    assert route.called and "card-c1" not in r.text


@respx.mock
def test_soft_delete_uses_delete_verb():
    route = respx.delete(f"{API_BASE}/v1/cards/c1").mock(
        return_value=httpx.Response(200, json={"ok": True})
    )
    r = _authed().post("/cards/c1/delete?view=active")
    assert route.called and "card-c1" not in r.text


@respx.mock
def test_failed_action_keeps_card_visible():
    respx.post(f"{API_BASE}/v1/cards/c1/archive").mock(return_value=httpx.Response(500, text="boom"))
    respx.get(f"{API_BASE}/v1/cards/c1").mock(return_value=httpx.Response(200, json=_card(id="c1", content="still here")))
    r = _authed().post("/cards/c1/archive?view=active")
    assert r.status_code == 200
    assert 'id="card-c1"' in r.text and "still here" in r.text
