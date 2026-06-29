"""Phase 7 — graph: nodes and edges render from the API, on a distinct opt-in
route, using the bare id/title/type the API provides. API mocked.
"""

import httpx
import respx
from starlette.testclient import TestClient

from app.main import create_app
from tests.conftest import API_BASE


def _authed() -> TestClient:
    respx.post(f"{API_BASE}/v1/auth/signin").mock(return_value=httpx.Response(200, json={"token": "jwt"}))
    c = TestClient(create_app())
    c.post("/login", data={"email": "a@b.com", "password": "pw"}, follow_redirects=False)
    return c


@respx.mock
def test_graph_renders_nodes_and_edges():
    respx.get(f"{API_BASE}/v1/graph/").mock(
        return_value=httpx.Response(200, json={
            "nodes": [
                {"id": "c1", "title": "Surreal", "type": "article"},
                {"id": "c2", "title": "HTMX", "type": "note"},
            ],
            "edges": [{"in": "c1", "out": "c2", "weight": 2.0}],
        })
    )
    r = _authed().get("/graph")
    assert r.status_code == 200
    assert "<svg" in r.text
    assert 'data-id="c1"' in r.text and 'data-id="c2"' in r.text
    assert "Surreal" in r.text and "HTMX" in r.text
    assert "<line" in r.text  # the edge


@respx.mock
def test_graph_skips_edges_to_unknown_nodes():
    respx.get(f"{API_BASE}/v1/graph/").mock(
        return_value=httpx.Response(200, json={
            "nodes": [{"id": "c1", "title": "Only", "type": "note"}],
            "edges": [{"in": "c1", "out": "ghost", "weight": 1.0}],
        })
    )
    r = _authed().get("/graph")
    assert r.status_code == 200
    assert "<line" not in r.text  # dangling edge dropped


@respx.mock
def test_graph_empty_state():
    respx.get(f"{API_BASE}/v1/graph/").mock(
        return_value=httpx.Response(200, json={"nodes": [], "edges": []})
    )
    r = _authed().get("/graph")
    assert r.status_code == 200 and "No connections yet" in r.text


@respx.mock
def test_graph_is_opt_in_only_fetched_on_open():
    # Visiting the wall must not fetch the graph.
    respx.get(f"{API_BASE}/v1/cards/").mock(return_value=httpx.Response(200, json={"cards": [], "total": 0}))
    graph_route = respx.get(f"{API_BASE}/v1/graph/").mock(
        return_value=httpx.Response(200, json={"nodes": [], "edges": []})
    )
    _authed().get("/")
    assert not graph_route.called
