"""Phase 8 — browser E2E of the real HTMX flows, against the in-memory fake API.

Covers the verifications deferred from earlier phases: signup→land→logout (2.3),
the grid renders (3.3), save→enrichment fill-in (4.2), archive (5.2), search
filter (6.2), and the graph view (7.2). Also fails on any uncaught JS error.

Skipped automatically if the Playwright chromium build isn't installed.
"""

from __future__ import annotations

import os
import socket
import subprocess
import time

import httpx
import pytest

playwright_api = pytest.importorskip("playwright.sync_api")
from playwright.sync_api import sync_playwright  # noqa: E402

API_PORT = 4010
APP_PORT = 4011
APP_URL = f"http://127.0.0.1:{APP_PORT}"
API_URL = f"http://127.0.0.1:{API_PORT}"


def _wait(url: str, timeout: float = 20.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            httpx.get(url, timeout=1.0)
            return
        except Exception:
            time.sleep(0.2)
    raise RuntimeError(f"server did not start: {url}")


def _free(port: int) -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) != 0


@pytest.fixture(scope="module")
def servers():
    if not _free(API_PORT) or not _free(APP_PORT):
        pytest.skip("E2E ports busy")
    root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    env = {
        **os.environ,
        "MYMIND_API_BASE": API_URL,
        "INSECURE_COOKIES": "1",
        "SESSION_SECRET": "e2e-secret",
        "PYTHONPATH": root,
    }
    py = os.path.join(root, ".venv", "bin", "python")
    api = subprocess.Popen([py, "-m", "uvicorn", "tests.e2e.fake_api:app", "--port", str(API_PORT)],
                           cwd=root, env=env)
    appp = subprocess.Popen([py, "-m", "uvicorn", "app.main:app", "--port", str(APP_PORT)],
                            cwd=root, env=env)
    try:
        _wait(f"{API_URL}/v1/graph/")
        _wait(f"{APP_URL}/healthz")
        yield
    finally:
        api.terminate()
        appp.terminate()
        api.wait(timeout=5)
        appp.wait(timeout=5)


@pytest.fixture()
def page(servers):
    httpx.post(f"{API_URL}/__reset")  # isolate each test
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context()
        pg = ctx.new_page()
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.errors = errors  # type: ignore[attr-defined]
        yield pg
        browser.close()
    assert not errors, f"uncaught JS errors: {errors}"


def _signup(page):
    page.goto(f"{APP_URL}/signup")
    page.fill('input[name="email"]', "e2e@example.com")
    page.fill('input[name="password"]', "password123")
    page.click('button[type="submit"]')
    page.wait_for_url(f"{APP_URL}/")


def test_signup_land_logout(page):
    _signup(page)
    assert "mymind" in page.content()
    assert "Your mind is clear" in page.content()  # empty wall
    page.click("text=Log out")
    page.wait_for_url(f"{APP_URL}/login")


def test_save_url_enriches_via_polling(page):
    _signup(page)
    page.fill('input[name="capture"]', "https://example.com/article")
    page.click('button[type="submit"]')
    # Optimistic: the pending card appears immediately.
    page.wait_for_selector("text=Enriching…", timeout=5000)
    # Polling completes enrichment and swaps in the preview.
    page.wait_for_selector("text=Enriched:", timeout=8000)


def test_save_note_then_archive(page):
    _signup(page)
    page.fill('input[name="capture"]', "remember the milk")
    page.click('button[type="submit"]')
    page.wait_for_selector("text=remember the milk")
    card = page.locator('[id^="card-"]').first
    card.hover()
    card.locator('button[aria-label="Archive"]').click()
    page.wait_for_selector("text=remember the milk", state="detached", timeout=5000)


def test_search_filters(page):
    _signup(page)
    for note in ("alpha note", "beta note"):
        page.fill('input[name="capture"]', note)
        page.click('button[type="submit"]')
        page.wait_for_selector(f"text={note}")
    # Type (not fill) so HTMX's keyup-debounced search fires.
    page.locator('input[name="q"]').press_sequentially("alpha", delay=30)
    page.wait_for_selector("text=result for", timeout=5000)
    assert page.locator("text=alpha note").count() == 1
    assert page.locator("text=beta note").count() == 0


def test_graph_view_renders(page):
    _signup(page)
    for note in ("one", "two"):
        page.fill('input[name="capture"]', note)
        page.click('button[type="submit"]')
        page.wait_for_selector(f"text={note}")
    page.goto(f"{APP_URL}/graph")
    page.wait_for_selector("svg", timeout=5000)
    assert page.locator("svg line").count() >= 1  # an edge between the two cards
