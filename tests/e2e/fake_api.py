"""A tiny in-memory stand-in for mymind-api, contract-exact for the routes the
FastHTML client uses. It exists only so the E2E suite can drive the real HTMX
flows in a browser without SurrealDB or the live service.

Enrichment is faked deterministically: a created card is `pending`, and the second
time it is fetched (the first poll) it flips to enriched — so the browser test can
watch the preview fill in.

Run: uvicorn tests.e2e.fake_api:app
"""

from __future__ import annotations

import itertools
import time

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

_CARDS: dict[str, dict] = {}
_POLLS: dict[str, int] = {}
_ids = itertools.count(1)


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _visible(card: dict, view: str) -> bool:
    if view == "deleted":
        return card.get("deleted_at") is not None
    if view == "archived":
        return card.get("deleted_at") is None and card.get("archived_at") is not None
    return card.get("deleted_at") is None and card.get("archived_at") is None


async def signin(request: Request):
    return JSONResponse({"token": "fake-jwt-token"})


async def signup(request: Request):
    return JSONResponse({"token": "fake-jwt-token"})


async def list_cards(request: Request):
    view = request.query_params.get("view", "active")
    cards = [c for c in _CARDS.values() if _visible(c, view)]
    cards.sort(key=lambda c: c["created_at"], reverse=True)
    return JSONResponse({"cards": cards, "total": len(cards)})


async def create_card(request: Request):
    body = await request.json()
    cid = f"c{next(_ids)}"
    card = {
        "id": cid, "user_id": "u1", "type": body.get("type", "note"),
        "tags": [], "metadata": {}, "created_at": _now(), "updated_at": _now(),
        "enrichment_status": "pending",
    }
    for k in ("url", "title", "content", "image_url"):
        if body.get(k) is not None:
            card[k] = body[k]
    _CARDS[cid] = card
    _POLLS[cid] = 0
    return JSONResponse(card)


async def get_card(request: Request):
    cid = request.path_params["id"]
    card = _CARDS.get(cid)
    if not card:
        return JSONResponse({"error": "not found"}, status_code=404)
    _POLLS[cid] = _POLLS.get(cid, 0) + 1
    # First poll completes enrichment.
    if _POLLS[cid] >= 1 and card.get("enrichment_status") == "pending":
        card["enrichment_status"] = "done"
        if card.get("type") == "article" and "title" not in card:
            card["title"] = "Enriched: " + (card.get("url") or "untitled")
            card["content"] = "A fetched preview of the link."
    return JSONResponse(card)


async def patch_card(request: Request):
    cid = request.path_params["id"]
    body = await request.json()
    if cid in _CARDS:
        _CARDS[cid].update({k: v for k, v in body.items() if k in ("title", "content", "tags")})
    return JSONResponse({"ok": True})


async def delete_card(request: Request):
    cid = request.path_params["id"]
    if cid in _CARDS:
        _CARDS[cid]["deleted_at"] = _now()
    return JSONResponse({"ok": True})


async def archive_card(request: Request):
    cid = request.path_params["id"]
    if cid in _CARDS:
        _CARDS[cid]["archived_at"] = _now()
    return JSONResponse({"ok": True})


async def restore_card(request: Request):
    cid = request.path_params["id"]
    if cid in _CARDS:
        _CARDS[cid]["deleted_at"] = None
        _CARDS[cid]["archived_at"] = None
    return JSONResponse({"ok": True})


async def search_cards(request: Request):
    q = request.query_params.get("q", "").lower()
    hits = [
        c for c in _CARDS.values()
        if c.get("deleted_at") is None
        and (q in (c.get("title") or "").lower() or q in (c.get("content") or "").lower())
    ]
    return JSONResponse({"cards": hits})


async def graph(request: Request):
    nodes = [
        {"id": c["id"], "title": c.get("title"), "type": c["type"]}
        for c in _CARDS.values() if c.get("deleted_at") is None
    ]
    edges = []
    if len(nodes) >= 2:
        edges.append({"in": nodes[0]["id"], "out": nodes[1]["id"], "weight": 1.0})
    return JSONResponse({"nodes": nodes, "edges": edges})


async def reset(request: Request):
    _CARDS.clear()
    _POLLS.clear()
    return JSONResponse({"ok": True})


app = Starlette(routes=[
    Route("/__reset", reset, methods=["POST"]),
    Route("/v1/auth/signin", signin, methods=["POST"]),
    Route("/v1/auth/signup", signup, methods=["POST"]),
    Route("/v1/cards/", list_cards, methods=["GET"]),
    Route("/v1/cards/", create_card, methods=["POST"]),
    Route("/v1/cards/{id}", get_card, methods=["GET"]),
    Route("/v1/cards/{id}", patch_card, methods=["PATCH"]),
    Route("/v1/cards/{id}", delete_card, methods=["DELETE"]),
    Route("/v1/cards/{id}/archive", archive_card, methods=["POST"]),
    Route("/v1/cards/{id}/restore", restore_card, methods=["POST"]),
    Route("/v1/search/", search_cards, methods=["GET"]),
    Route("/v1/graph/", graph, methods=["GET"]),
])
