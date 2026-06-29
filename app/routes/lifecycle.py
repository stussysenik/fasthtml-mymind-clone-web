"""Card lifecycle — archive / restore / soft-delete.

Each action is an HTMX POST targeting the card's own `#card-<id>` node with an
outerHTML swap. On success the card leaves the current view (the node is removed);
it reappears in the destination view on the next load. On API error the card is
left in place so nothing silently disappears.
"""

from __future__ import annotations

from app import api
from app.components.cards import card_view
from app.session import current_token


def register(app) -> None:
    async def _act(sess, cid: str, view: str, action) -> str:
        token = current_token(sess)
        try:
            await action(token, cid)
        except api.ApiError:
            # Leave the card visible if the action failed.
            try:
                return card_view(await api.card_get(token, cid), view)
            except api.ApiError:
                return ""
        return ""  # removed from this view

    @app.post("/cards/{cid}/archive")
    async def archive(sess, cid: str, view: str = "active"):
        return await _act(sess, cid, view, api.card_archive)

    @app.post("/cards/{cid}/restore")
    async def restore(sess, cid: str, view: str = "active"):
        return await _act(sess, cid, view, api.card_restore)

    @app.post("/cards/{cid}/delete")
    async def delete(sess, cid: str, view: str = "active"):
        return await _act(sess, cid, view, api.card_delete)
