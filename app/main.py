"""FastHTML application entry point.

`UI = f(state)`: routes fetch immutable data from the API seam and render
components; interactivity is HTMX intents returning HTML fragments. There is no
client store — the server response is the state.
"""

from __future__ import annotations

from fasthtml.common import FastHTML, serve
from monsterui.all import Theme

from app.config import config

# MonsterUI supplies the Tailwind + DaisyUI runtime and theme headers.
_hdrs = Theme.blue.headers()


def create_app() -> FastHTML:
    app = FastHTML(
        hdrs=_hdrs,
        secret_key=config.session_secret,
        session_cookie="mymind_session",
        same_site="lax",
        sess_https_only=config.secure_cookies,
    )

    @app.get("/healthz")
    def healthz():
        # Liveness only — does not touch the upstream API.
        return {"status": "ok"}

    return app


app = create_app()

if __name__ == "__main__":
    serve(app="app.main")
