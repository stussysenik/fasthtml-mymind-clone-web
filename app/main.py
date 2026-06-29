"""FastHTML application entry point.

`UI = f(state)`: routes fetch immutable data from the API seam and render
components; interactivity is HTMX intents returning HTML fragments. There is no
client store — the server response is the state.
"""

from __future__ import annotations

from fasthtml.common import Beforeware, FastHTML, RedirectResponse, serve
from monsterui.all import Theme

from app.config import config
from app.routes import auth, capture, feed, graph, lifecycle, search
from app.session import current_token

# MonsterUI supplies the Tailwind + DaisyUI runtime and theme headers.
_hdrs = Theme.blue.headers()

# Public routes (everything else fails closed and redirects to /login).
_PUBLIC = [
    r"/login",
    r"/signup",
    r"/logout",
    r"/healthz",
    r"/favicon\.ico",
    r"/static/.*",
    r".*\.(css|js|ico|png|svg|woff2?|map)",
]


def _require_auth(req, sess):
    """Fail closed: no valid token → redirect to /login, issue no API request."""
    if not current_token(sess):
        return RedirectResponse("/login", status_code=303)


def create_app() -> FastHTML:
    app = FastHTML(
        hdrs=_hdrs,
        before=Beforeware(_require_auth, skip=_PUBLIC),
        secret_key=config.session_secret,
        session_cookie="mymind_session",
        same_site="lax",
        sess_https_only=config.secure_cookies,
    )

    @app.get("/healthz")
    def healthz():
        # Liveness only — does not touch the upstream API.
        return {"status": "ok"}

    auth.register(app)
    feed.register(app)
    capture.register(app)
    lifecycle.register(app)
    search.register(app)
    graph.register(app)

    return app


app = create_app()

if __name__ == "__main__":
    serve(app="app.main")
