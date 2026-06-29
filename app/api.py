"""The one API seam. Every HTTP call to mymind-api goes through here.

Pages and components import *only* this module — never `httpx`, never the
generated `app.mymind_client` package directly. A contract change is absorbed by
regenerating the client (`scripts/generate_client.sh`) and adjusting this file;
callers stay untouched.

Returns plain, immutable-by-convention dicts (`Card`) rather than the generated
attrs models, so the rest of the app is data-oriented and the generated package
is a private implementation detail of this seam.
"""

from __future__ import annotations

from typing import Any

from app.config import config
from app.mymind_client.api.auth import post_v1_auth_signin, post_v1_auth_signup
from app.mymind_client.api.cards import (
    delete_v1_cards_by_id,
    get_v1_cards,
    get_v1_cards_by_id,
    patch_v1_cards_by_id,
    post_v1_cards,
    post_v1_cards_by_id_archive,
    post_v1_cards_by_id_restore,
)
from app.mymind_client.api.graph import get_v1_graph
from app.mymind_client.api.search import get_v1_search
from app.mymind_client.client import AuthenticatedClient, Client
from app.mymind_client.models.get_v1_cards_view import GetV1CardsView
from app.mymind_client.models.patch_v1_cards_by_id_json_body import PatchV1CardsByIdJsonBody
from app.mymind_client.models.post_v1_auth_signin_json_body import PostV1AuthSigninJsonBody
from app.mymind_client.models.post_v1_auth_signup_json_body import PostV1AuthSignupJsonBody
from app.mymind_client.models.post_v1_cards_json_body import PostV1CardsJsonBody

Card = dict[str, Any]

_TIMEOUT = 15.0


class ApiError(Exception):
    """A non-2xx response from mymind-api. Carries the status and a message so
    callers (login forms, route handlers) can branch on it instead of crashing."""

    def __init__(self, status: int, message: str) -> None:
        super().__init__(f"{status}: {message}")
        self.status = status
        self.message = message


def _anon() -> Client:
    return Client(base_url=config.api_base, timeout=_TIMEOUT, verify_ssl=config.secure_cookies)


def _auth(token: str) -> AuthenticatedClient:
    # AuthenticatedClient sends `Authorization: Bearer <token>` on every request.
    return AuthenticatedClient(
        base_url=config.api_base, token=token, timeout=_TIMEOUT, verify_ssl=config.secure_cookies
    )


def _check(resp: Any) -> Any:
    """Raise ApiError on any non-2xx; return the parsed body otherwise."""
    if not 200 <= resp.status_code < 300:
        message = ""
        try:
            body = resp.content.decode() if isinstance(resp.content, bytes) else str(resp.content)
            import json

            parsed = json.loads(body)
            message = parsed.get("error") or parsed.get("message") or body
        except Exception:
            message = getattr(resp, "content", b"").decode(errors="replace") if resp.content else ""
        raise ApiError(resp.status_code, message or "request failed")
    return resp.parsed


def _to_dict(model: Any) -> dict[str, Any]:
    return model.to_dict() if hasattr(model, "to_dict") else dict(model)


# --- auth -------------------------------------------------------------------

async def auth_signin(email: str, password: str) -> str:
    """POST /v1/auth/signin → JWT. Raises ApiError(401) on bad credentials."""
    body = PostV1AuthSigninJsonBody.from_dict({"email": email, "password": password})
    async with _anon() as c:
        resp = await post_v1_auth_signin.asyncio_detailed(client=c, body=body)
    return _to_dict(_check(resp))["token"]


async def auth_signup(email: str, password: str) -> str:
    """POST /v1/auth/signup → JWT. Raises ApiError(409) if the email exists."""
    body = PostV1AuthSignupJsonBody.from_dict({"email": email, "password": password})
    async with _anon() as c:
        resp = await post_v1_auth_signup.asyncio_detailed(client=c, body=body)
    return _to_dict(_check(resp))["token"]


# --- cards ------------------------------------------------------------------

async def cards_list(
    token: str,
    view: str = "active",
    type: str | None = None,
    tag: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> dict[str, Any]:
    """GET /v1/cards → {"cards": [Card], "total": int}."""
    kwargs: dict[str, Any] = {"view": GetV1CardsView(view), "limit": limit, "offset": offset}
    if type is not None:
        kwargs["type_"] = type
    if tag is not None:
        kwargs["tag"] = tag
    async with _auth(token) as c:
        resp = await get_v1_cards.asyncio_detailed(client=c, **kwargs)
    data = _to_dict(_check(resp))
    return {"cards": data.get("cards", []), "total": data.get("total", 0)}


async def card_get(token: str, card_id: str) -> Card:
    """GET /v1/cards/:id → Card. Raises ApiError(404) if missing."""
    async with _auth(token) as c:
        resp = await get_v1_cards_by_id.asyncio_detailed(id=card_id, client=c)
    return _to_dict(_check(resp))


async def card_create(
    token: str,
    type: str,
    url: str | None = None,
    title: str | None = None,
    content: str | None = None,
    image_url: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> Card:
    """POST /v1/cards → the created Card (enrichment_status='pending')."""
    payload: dict[str, Any] = {"type": type}
    for key, value in (
        ("url", url),
        ("title", title),
        ("content", content),
        ("image_url", image_url),
        ("metadata", metadata),
    ):
        if value is not None:
            payload[key] = value
    body = PostV1CardsJsonBody.from_dict(payload)
    async with _auth(token) as c:
        resp = await post_v1_cards.asyncio_detailed(client=c, body=body)
    return _to_dict(_check(resp))


async def card_patch(
    token: str,
    card_id: str,
    title: str | None = None,
    content: str | None = None,
    tags: list[str] | None = None,
) -> None:
    """PATCH /v1/cards/:id. Only the provided fields are sent."""
    payload: dict[str, Any] = {}
    if title is not None:
        payload["title"] = title
    if content is not None:
        payload["content"] = content
    if tags is not None:
        payload["tags"] = tags
    body = PatchV1CardsByIdJsonBody.from_dict(payload)
    async with _auth(token) as c:
        resp = await patch_v1_cards_by_id.asyncio_detailed(id=card_id, client=c, body=body)
    _check(resp)


async def card_delete(token: str, card_id: str) -> None:
    """DELETE /v1/cards/:id (soft-delete → trash view)."""
    async with _auth(token) as c:
        resp = await delete_v1_cards_by_id.asyncio_detailed(id=card_id, client=c)
    _check(resp)


async def card_archive(token: str, card_id: str) -> None:
    """POST /v1/cards/:id/archive."""
    async with _auth(token) as c:
        resp = await post_v1_cards_by_id_archive.asyncio_detailed(id=card_id, client=c)
    _check(resp)


async def card_restore(token: str, card_id: str) -> None:
    """POST /v1/cards/:id/restore."""
    async with _auth(token) as c:
        resp = await post_v1_cards_by_id_restore.asyncio_detailed(id=card_id, client=c)
    _check(resp)


# --- search & graph ---------------------------------------------------------

async def search(token: str, q: str) -> list[Card]:
    """GET /v1/search?q= → [Card]. Caller guards against the empty query."""
    async with _auth(token) as c:
        resp = await get_v1_search.asyncio_detailed(client=c, q=q)
    return _to_dict(_check(resp)).get("cards", [])


async def graph_get(token: str) -> dict[str, Any]:
    """GET /v1/graph → {"nodes": [...], "edges": [...]}."""
    async with _auth(token) as c:
        resp = await get_v1_graph.asyncio_detailed(client=c)
    data = _to_dict(_check(resp))
    return {"nodes": data.get("nodes", []), "edges": data.get("edges", [])}
