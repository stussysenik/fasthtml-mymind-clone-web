"""Server-side session: the signed cookie carries only an opaque session id; the
JWT lives in a server-side store keyed by that id. The token therefore never
travels to the client (not even inside the signed cookie), which is the
design's "server-side session, not the raw JWT in a cookie" decision.

The store is in-memory: simple and correct for the single-instance v1 deploy.
Tokens drop on restart (users re-login) and it is not shared across instances —
swap this module's `_STORE` for Redis/Memcached when scaling horizontally.
"""

from __future__ import annotations

import secrets

# session id -> JWT.
_STORE: dict[str, str] = {}

_SID = "sid"


def establish(sess, token: str) -> None:
    """Mint a fresh session id, store the JWT against it, put only the id in the
    (signed, HttpOnly) cookie."""
    sid = secrets.token_urlsafe(32)
    _STORE[sid] = token
    sess[_SID] = sid


def current_token(sess) -> str | None:
    """The JWT for this session, or None if unauthenticated."""
    sid = sess.get(_SID)
    if not sid:
        return None
    return _STORE.get(sid)


def clear(sess) -> None:
    """Drop the server-side token and the cookie's session id."""
    sid = sess.pop(_SID, None)
    if sid:
        _STORE.pop(sid, None)
