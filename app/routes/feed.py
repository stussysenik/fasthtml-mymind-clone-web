"""The wall — the home route. Server-renders the masonry feed for the selected
view (active / archived / trash) from a single seam call. View is a query param,
not client state.
"""

from __future__ import annotations

from fasthtml.common import Div, P
from monsterui.all import TextT

from app import api
from app.components.cards import wall_grid
from app.components.layout import app_shell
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
        count = data["total"]
        return app_shell(
            Div(
                P(
                    f"{count} card{'s' if count != 1 else ''}",
                    cls=TextT.muted + " text-sm mb-4 capitalize",
                ),
                Div(wall_grid(data["cards"], view), id="wall"),
            ),
            active_view=view,
            title="mymind",
        )
