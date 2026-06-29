"""Phase 2 — auth & session: fail-closed redirects, session establishment on
successful signin/signup, error re-render on rejection, and logout clearing.
The API is mocked with respx; no network is touched.
"""

import httpx
import respx
from starlette.testclient import TestClient

from app.main import create_app
from tests.conftest import API_BASE


def _client() -> TestClient:
    app = create_app()

    @app.get("/__protected")
    def _protected():
        return "secret-wall"

    return TestClient(app)


def test_protected_route_fails_closed():
    c = _client()
    r = c.get("/__protected", follow_redirects=False)
    assert r.status_code == 303
    assert r.headers["location"] == "/login"


def test_login_page_renders():
    r = _client().get("/login")
    assert r.status_code == 200
    assert "Sign in" in r.text and "Password" in r.text


@respx.mock
def test_successful_signin_establishes_session():
    respx.post(f"{API_BASE}/v1/auth/signin").mock(
        return_value=httpx.Response(200, json={"token": "minted-jwt"})
    )
    c = _client()
    r = c.post("/login", data={"email": "a@b.com", "password": "pw"}, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/"
    # Session now lets the protected route through.
    r2 = c.get("/__protected", follow_redirects=False)
    assert r2.status_code == 200 and "secret-wall" in r2.text
    # The session cookie is HttpOnly (not readable by client JS).
    set_cookie = r.headers.get("set-cookie", "")
    assert "mymind_session" in set_cookie and "httponly" in set_cookie.lower()


@respx.mock
def test_rejected_signin_establishes_no_session():
    respx.post(f"{API_BASE}/v1/auth/signin").mock(
        return_value=httpx.Response(401, json={"error": "invalid credentials"})
    )
    c = _client()
    r = c.post("/login", data={"email": "a@b.com", "password": "bad"}, follow_redirects=False)
    assert r.status_code == 200
    assert "Invalid email or password" in r.text
    # Still locked out.
    assert c.get("/__protected", follow_redirects=False).status_code == 303


@respx.mock
def test_rejected_signup_409_re_renders():
    respx.post(f"{API_BASE}/v1/auth/signup").mock(
        return_value=httpx.Response(409, json={"error": "exists"})
    )
    c = _client()
    r = c.post("/signup", data={"email": "dup@b.com", "password": "pw"}, follow_redirects=False)
    assert r.status_code == 200 and "Could not sign up" in r.text


@respx.mock
def test_logout_clears_session():
    respx.post(f"{API_BASE}/v1/auth/signin").mock(
        return_value=httpx.Response(200, json={"token": "minted-jwt"})
    )
    c = _client()
    c.post("/login", data={"email": "a@b.com", "password": "pw"}, follow_redirects=False)
    assert c.get("/__protected", follow_redirects=False).status_code == 200
    r = c.get("/logout", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/login"
    assert c.get("/__protected", follow_redirects=False).status_code == 303
