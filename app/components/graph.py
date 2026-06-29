"""Graph rendering — a server-rendered SVG of the related-cards graph.

The API supplies nodes and edges; this module does layout only (a deterministic
circular placement) and draws them. No client-side graph computation, no JS — it
stays within the hypermedia paradigm and is fully unit-testable.
"""

from __future__ import annotations

import math

from fasthtml.common import A, Div, P, Span
from fasthtml.svg import Circle, G, Line, Svg, Text, Title
from monsterui.all import TextT, UkIcon

_SIZE = 820
_CENTER = _SIZE / 2
_RADIUS = _SIZE / 2 - 80

# Type → colour, reused for nodes and the legend.
_TYPE_COLOR = {
    "article": "#3b82f6",
    "image": "#10b981",
    "note": "#f59e0b",
    "product": "#ec4899",
    "book": "#8b5cf6",
    "video": "#ef4444",
    "social": "#06b6d4",
    "movie": "#f97316",
    "audio": "#14b8a6",
}
_DEFAULT_COLOR = "#94a3b8"


def _color(t: str) -> str:
    return _TYPE_COLOR.get(t, _DEFAULT_COLOR)


def _positions(nodes: list[dict]) -> dict[str, tuple[float, float]]:
    """Deterministic circular layout keyed by bare node id."""
    n = max(len(nodes), 1)
    pos: dict[str, tuple[float, float]] = {}
    for i, node in enumerate(nodes):
        angle = 2 * math.pi * i / n - math.pi / 2
        pos[node["id"]] = (
            _CENTER + _RADIUS * math.cos(angle),
            _CENTER + _RADIUS * math.sin(angle),
        )
    return pos


def _legend(types: set[str]):
    items = [
        Span(
            Span(cls="inline-block w-2.5 h-2.5 rounded-full", style=f"background:{_color(t)}"),
            t,
            cls="inline-flex items-center gap-1.5 text-xs capitalize text-base-content/60",
        )
        for t in sorted(types)
    ]
    return Div(*items, cls="flex flex-wrap gap-3 mt-4 justify-center")


def graph_svg(nodes: list[dict], edges: list[dict]):
    if not nodes:
        return Div(
            UkIcon("share-2", height=40, width=40, cls="text-base-content/20 mx-auto"),
            P("No connections yet", cls=TextT.bold + " text-lg mt-3"),
            P("As your mind grows, related cards link up here.", cls=TextT.muted + " text-sm"),
            cls="text-center py-24 max-w-sm mx-auto",
        )

    pos = _positions(nodes)

    # Edges first (drawn under nodes). Skip any referencing an unknown node.
    max_w = max((e.get("weight", 1) or 1) for e in edges) if edges else 1
    edge_els = []
    for e in edges:
        a, b = pos.get(e.get("in")), pos.get(e.get("out"))
        if not a or not b:
            continue
        opacity = 0.15 + 0.45 * (float(e.get("weight", 1) or 1) / max_w)
        edge_els.append(
            Line(x1=a[0], y1=a[1], x2=b[0], y2=b[1], stroke="currentColor",
                 stroke_width=1, stroke_opacity=round(opacity, 3))
        )

    node_els = []
    for node in nodes:
        x, y = pos[node["id"]]
        label = (node.get("title") or node.get("type") or "")[:22]
        # Push labels outward from the centre so they don't overlap the circle.
        lx = _CENTER + (_RADIUS + 18) * (x - _CENTER) / _RADIUS
        anchor = "start" if x >= _CENTER else "end"
        node_els.append(
            G(
                Title(node.get("title") or node.get("type") or node["id"]),
                Circle(cx=x, cy=y, r=7, fill=_color(node.get("type", "")), stroke="white", stroke_width=1.5),
                Text(label, x=lx, y=y + 3, text_anchor=anchor, cls="text-[10px] fill-current opacity-60"),
                **{"data-id": node["id"]},
            )
        )

    svg = Svg(
        G(*edge_els, cls="text-base-content"),
        G(*node_els),
        viewBox=f"0 0 {_SIZE} {_SIZE}",
        cls="w-full h-auto max-h-[80vh] mx-auto",
        role="img",
        **{"aria-label": f"Graph of {len(nodes)} cards and {len(edge_els)} connections"},
    )
    types = {n.get("type", "") for n in nodes}
    return Div(svg, _legend(types))
