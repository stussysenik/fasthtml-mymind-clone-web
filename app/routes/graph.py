"""Graph view — a distinct, opt-in route. Fetches the graph from the API only when
opened, and renders it without blocking the wall, capture, or search.
"""

from __future__ import annotations

from fasthtml.common import A, Div
from monsterui.all import H2, UkIcon

from app import api
from app.components.graph import graph_svg
from app.components.layout import app_shell
from app.session import current_token


def register(app) -> None:
    @app.get("/graph")
    async def graph(sess):
        token = current_token(sess)
        data = await api.graph_get(token)
        return app_shell(
            Div(
                A(UkIcon("arrow-left"), "Back to wall", href="/", cls="link text-sm inline-flex items-center gap-1"),
                H2("Your mind, connected", cls="font-bold tracking-tight mt-2 mb-1"),
                cls="mb-4",
            ),
            graph_svg(data["nodes"], data["edges"]),
            title="Graph · mymind",
        )
