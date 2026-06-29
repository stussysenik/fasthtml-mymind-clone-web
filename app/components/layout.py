"""Page shells. Components are pure functions of data — they render and dispatch
HTMX intents, they never call the API.
"""

from __future__ import annotations

from fasthtml.common import A, Div, Form, Title
from monsterui.all import (
    H3,
    Button,
    ButtonT,
    Container,
    DivFullySpaced,
    DivLAligned,
    Input,
    UkIcon,
)

VIEWS = ("active", "archived", "trash")


def capture_bar():
    """The save box. Submitting POSTs to /cards and swaps the fresh wall into #wall;
    the input clears on a successful save."""
    return Form(
        DivLAligned(
            Input(
                name="capture",
                placeholder="Save a thought, or paste a link…",
                cls="flex-1",
                autocomplete="off",
                required=True,
                aria_label="Save a card",
            ),
            Button(UkIcon("plus"), "Save", cls=ButtonT.primary, type="submit"),
            cls="gap-2",
        ),
        hx_post="/cards",
        hx_target="#wall",
        hx_swap="innerHTML",
        hx_on__after_request="if(event.detail.successful) this.reset()",
        cls="mb-6",
    )


def auth_shell(*content, title: str = "mymind"):
    """Minimal centered shell for the login / signup pages (no nav)."""
    return Title(title), Container(
        Div(*content, cls="mx-auto max-w-sm w-full mt-24"),
        cls="min-h-screen",
    )


def _nav(active_view: str, q: str = ""):
    """Top bar: brand, view switch, search box, capture + logout."""
    def view_link(v: str):
        is_on = v == active_view
        return A(
            v.capitalize(),
            href=f"/?view={v}",
            cls=f"px-3 py-1.5 rounded-full text-sm capitalize {'bg-primary text-primary-content' if is_on else 'hover:bg-base-200'}",
            **({"aria-current": "page"} if is_on else {}),
        )

    search = Form(
        Input(
            name="q",
            value=q,
            placeholder="Search your mind…",
            cls="w-full",
            hx_get="/search",
            hx_target="#wall",
            hx_trigger="keyup changed delay:300ms, search",
            hx_push_url="false",
            autocomplete="off",
            type="search",
            aria_label="Search cards",
        ),
        cls="flex-1 max-w-md",
        onsubmit="return false",
        role="search",
    )

    return DivFullySpaced(
        DivLAligned(
            A(H3("mymind", cls="font-bold tracking-tight"), href="/"),
            Div(*[view_link(v) for v in VIEWS], cls="hidden sm:flex gap-1 ml-4"),
            cls="gap-2",
        ),
        search,
        DivLAligned(
            A(UkIcon("share-2"), href="/graph", cls="btn btn-ghost btn-sm", title="Graph view"),
            A("Log out", href="/logout", cls=ButtonT.ghost + " btn btn-sm"),
            cls="gap-1",
        ),
        cls="py-3 gap-4 border-b border-base-200 sticky top-0 bg-base-100/90 backdrop-blur z-20 px-4",
    )


def app_shell(*content, active_view: str = "active", q: str = "", title: str = "mymind"):
    """Authenticated shell with nav, used by the wall / search / graph pages."""
    return Title(title), Div(
        _nav(active_view, q),
        Container(*content, cls="py-6"),
    )
