"""Capture — optimistic save and enrichment polling.

Save creates the card via the seam (`POST /v1/cards`) and immediately re-renders
the active wall, so the new `pending` card appears at once. Each pending card
polls `GET /cards/:id/poll`; once the API reports enrichment is done, the swapped
fragment carries no poll trigger, so polling stops. No enrichment runs here.
"""

from __future__ import annotations

from fasthtml.common import Div

from app import api
from app.components.cards import card_view, wall_contents
from app.session import current_token


def _looks_like_url(text: str) -> bool:
    return text.startswith("http://") or text.startswith("https://")


def register(app) -> None:
    @app.post("/cards")
    async def create(sess, capture: str = ""):
        token = current_token(sess)
        text = capture.strip()
        if text:
            # A link becomes an article (enrichment may refine its type); free text
            # becomes a note. Either way the API returns it immediately as 'pending'.
            if _looks_like_url(text):
                await api.card_create(token, type="article", url=text)
            else:
                await api.card_create(token, type="note", content=text)
        data = await api.cards_list(token, view="active")
        return wall_contents(data["cards"], "active", total=data["total"])

    @app.get("/cards/{cid}/poll")
    async def poll(sess, cid: str, view: str = "active"):
        token = current_token(sess)
        try:
            card = await api.card_get(token, cid)
        except api.ApiError:
            # Card vanished (e.g. deleted) — remove the polling node so it stops.
            return Div(id=f"card-{cid}")
        return card_view(card, view)
