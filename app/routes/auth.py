"""Signup / signin / logout. These are the only unauthenticated routes; they call
the API's /v1/auth/* and, on success, establish a server-side session. The app
never mints or validates a token itself.
"""

from __future__ import annotations

from fasthtml.common import A, Div, Form, P, RedirectResponse
from monsterui.all import Alert, AlertT, Button, ButtonT, Card, H2, LabelInput, Subtitle

from app import api
from app.components.layout import auth_shell
from app.session import clear, establish


def _form(action: str, cta: str, *, email: str = "", error: str | None = None):
    return auth_shell(
        Card(
            Div(
                H2("mymind", cls="font-bold tracking-tight"),
                Subtitle("Your extended mind — save anything, find it later."),
                cls="space-y-1 mb-6",
            ),
            Alert(error, cls=AlertT.error + " mb-4") if error else "",
            Form(
                LabelInput("Email", id="email", type="email", value=email, required=True, autofocus=True),
                LabelInput("Password", id="password", type="password", required=True),
                Button(cta, cls=ButtonT.primary + " w-full mt-2", type="submit"),
                method="post",
                action=action,
                cls="space-y-4",
            ),
            _switch(action),
        ),
        title=f"{cta} · mymind",
    )


def _switch(action: str):
    if action == "/login":
        return P("New here? ", A("Create an account", href="/signup", cls="link"), cls="text-sm mt-4 text-center")
    return P("Already have an account? ", A("Sign in", href="/login", cls="link"), cls="text-sm mt-4 text-center")


def register(app) -> None:
    @app.get("/login")
    def login_page():
        return _form("/login", "Sign in")

    @app.get("/signup")
    def signup_page():
        return _form("/signup", "Create account")

    @app.post("/login")
    async def login(sess, email: str = "", password: str = ""):
        try:
            token = await api.auth_signin(email, password)
        except api.ApiError:
            # Fail closed: no session established; re-render with a generic error.
            return _form("/login", "Sign in", email=email, error="Invalid email or password.")
        establish(sess, token)
        return RedirectResponse("/", status_code=303)

    @app.post("/signup")
    async def signup(sess, email: str = "", password: str = ""):
        try:
            token = await api.auth_signup(email, password)
        except api.ApiError:
            return _form(
                "/signup", "Create account", email=email,
                error="Could not sign up — that email may already be in use.",
            )
        establish(sess, token)
        return RedirectResponse("/", status_code=303)

    @app.get("/logout")
    def logout(sess):
        clear(sess)
        return RedirectResponse("/login", status_code=303)
