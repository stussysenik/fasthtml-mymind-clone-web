"""Search — keyword search served by the API. Live and debounced from the nav
input; returns the `#wall` body fragment. An empty query restores the active wall
rather than calling the API with a blank term.
"""

from __future__ import annotations

from app import api
from app.components.cards import wall_contents
from app.session import current_token


def register(app) -> None:
    @app.get("/search")
    async def search(sess, q: str = ""):
        token = current_token(sess)
        term = q.strip()
        if not term:
            data = await api.cards_list(token, view="active")
            return wall_contents(data["cards"], "active", total=data["total"])
        results = await api.search(token, term)
        n = len(results)
        label = f"{n} result{'s' if n != 1 else ''} for “{term}”"
        return wall_contents(results, "active", label=label)
