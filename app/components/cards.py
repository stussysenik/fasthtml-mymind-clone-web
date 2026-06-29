"""Card rendering — pure functions of card data. Type-aware, sparse-safe (a card
with no enriched fields yet still renders), and the unit the HTMX flows target
(each card is wrapped in `#card-<id>`).
"""

from __future__ import annotations

from urllib.parse import urlparse

from fasthtml.common import A, Div, Img, P, Span
from monsterui.all import Button, Card, TextT, UkIcon

# A small glyph per card type (lucide icon names shipped with MonsterUI).
_TYPE_ICON = {
    "article": "newspaper",
    "image": "image",
    "note": "sticky-note",
    "product": "shopping-bag",
    "book": "book",
    "video": "play",
    "social": "at-sign",
    "movie": "film",
    "audio": "music",
}

# Masonry: pure CSS columns — no JS, no layout library. Cards avoid breaking across
# columns; the column count scales with the viewport.
_GRID_CLS = "columns-1 sm:columns-2 lg:columns-3 xl:columns-4 gap-4"


def _domain(url: str | None) -> str | None:
    if not url:
        return None
    try:
        host = urlparse(url).netloc
        return host[4:] if host.startswith("www.") else host
    except Exception:
        return None


def _is_pending(card: dict) -> bool:
    return card.get("enrichment_status") == "pending"


def _type_badge(card: dict):
    typ = card.get("type", "note")
    return Span(
        UkIcon(_TYPE_ICON.get(typ, "tag"), height=13, width=13),
        typ,
        cls="inline-flex items-center gap-1 text-xs text-base-content/50 capitalize",
    )


def _actions(card: dict, view: str):
    """Lifecycle controls (wired to HTMX endpoints in Phase 5)."""
    cid = card["id"]
    target = f"#card-{cid}"

    def act(icon, path, label, confirm=None):
        # A real <button> so it's keyboard-reachable; visible on hover and on focus.
        attrs = {
            "hx_post": f"{path}?view={view}",
            "hx_target": target,
            "hx_swap": "outerHTML",
            "type": "button",
            "title": label,
            "aria-label": label,
            "cls": "btn btn-ghost btn-xs opacity-0 group-hover:opacity-100 "
            "focus-visible:opacity-100 transition",
        }
        if confirm:
            attrs["hx_confirm"] = confirm
        return Button(UkIcon(icon, height=15, width=15), **attrs)

    controls = []
    if view == "active":
        controls = [
            act("archive", f"/cards/{cid}/archive", "Archive"),
            act("trash-2", f"/cards/{cid}/delete", "Move to trash", confirm="Move this card to trash?"),
        ]
    elif view == "archived":
        controls = [
            act("rotate-ccw", f"/cards/{cid}/restore", "Restore"),
            act("trash-2", f"/cards/{cid}/delete", "Move to trash"),
        ]
    elif view == "trash":
        controls = [act("rotate-ccw", f"/cards/{cid}/restore", "Restore")]
    return Div(*controls, cls="flex gap-0.5")


def _body(card: dict):
    typ = card.get("type", "note")
    title = card.get("title")
    content = card.get("content")
    url = card.get("url")
    image_url = card.get("image_url")
    domain = _domain(url)

    parts = []

    # Image-forward types lead with the image.
    if image_url:
        parts.append(
            Img(
                src=image_url,
                alt=title or "",
                loading="lazy",
                cls="w-full rounded-lg mb-2 object-cover",
            )
        )

    if title:
        node = A(title, href=url, target="_blank", rel="noopener") if url else Span(title)
        parts.append(P(node, cls=TextT.bold + " leading-snug"))

    # Notes are text-forward: show the content prominently when there's no title.
    if content:
        parts.append(P(content, cls=("leading-relaxed" if typ == "note" and not title else TextT.muted + " text-sm mt-1 line-clamp-4")))

    # A bare URL card before enrichment: show the link so it isn't empty.
    if url and not title and not content:
        parts.append(P(A(domain or url, href=url, target="_blank", rel="noopener", cls="link"), cls="break-all text-sm"))

    if _is_pending(card) and not title and not content and not image_url:
        parts.append(P("Enriching…", cls="text-sm text-base-content/40 animate-pulse"))

    footer = Div(
        _type_badge(card),
        Span(domain, cls="text-xs text-base-content/40 truncate") if domain and title else "",
        cls="flex items-center justify-between gap-2 mt-3",
    )
    parts.append(footer)
    return parts


def card_view(card: dict, view: str = "active"):
    """One card, wrapped in its stable `#card-<id>` host for HTMX swaps."""
    cid = card["id"]
    inner = Card(
        Div(_actions(card, view), cls="absolute top-1 right-1 z-10"),
        *_body(card),
        cls="relative group hover:shadow-md transition-shadow"
        + (" opacity-70" if _is_pending(card) else ""),
    )
    attrs = {"id": f"card-{cid}", "cls": "break-inside-avoid mb-4"}
    if _is_pending(card):
        # Poll until enrichment completes, then swap in the enriched card (Phase 4).
        attrs.update(
            hx_get=f"/cards/{cid}/poll?view={view}",
            hx_trigger="every 2s",
            hx_swap="outerHTML",
        )
    return Div(inner, **attrs)


def empty_state(view: str):
    messages = {
        "active": ("Your mind is clear", "Save a link or jot a note to begin filling your wall."),
        "archived": ("Nothing archived", "Cards you archive will rest here."),
        "trash": ("Trash is empty", "Deleted cards land here before they're gone."),
    }
    head, sub = messages.get(view, messages["active"])
    return Div(
        UkIcon("sparkles", height=40, width=40, cls="text-base-content/20 mx-auto"),
        P(head, cls=TextT.bold + " text-lg mt-3"),
        P(sub, cls=TextT.muted + " text-sm"),
        cls="text-center py-24 max-w-sm mx-auto",
    )


def wall_grid(cards: list[dict], view: str = "active"):
    """The masonry grid (or empty state)."""
    if not cards:
        return empty_state(view)
    return Div(*[card_view(c, view) for c in cards], cls=_GRID_CLS)


def wall_contents(cards: list[dict], view: str = "active", label: str | None = None, total: int | None = None):
    """The full inner body of `#wall` (count line + grid). Returned on first paint
    and by every HTMX swap into `#wall`, so capture/search/lifecycle all stay in sync.
    """
    n = total if total is not None else len(cards)
    head = label if label is not None else f"{n} card{'s' if n != 1 else ''}"
    return (
        P(head, cls=TextT.muted + " text-sm mb-4"),
        wall_grid(cards, view),
    )
