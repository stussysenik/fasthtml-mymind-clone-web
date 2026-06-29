"""The wall — the home route. Server-renders the masonry feed for the selected
view (active / archived / trash) from a single seam call. View is a query param,
not client state.
"""

from __future__ import annotations

from fasthtml.common import Div

from app import api
from app.components.cards import wall_contents
from app.components.layout import app_shell, capture_bar
from app.session import current_token

# UI view name → API view name (the API calls trash "deleted").
_VIEW_TO_API = {"active": "active", "archived": "archived", "trash": "deleted"}


def normalize_view(view: str) -> str:
    return view if view in _VIEW_TO_API else "active"


def register(app) -> None:
    @app.get("/")
    async def home(sess, view: str = "active"):
        view = normalize_view(view)
        token = current_token(sess)
        data = await api.cards_list(token, view=_VIEW_TO_API[view])
        return app_shell(
            capture_bar(),
            Div(*wall_contents(data["cards"], view, total=data["total"]), id="wall"),
            active_view=view,
            title="mymind",
        )
