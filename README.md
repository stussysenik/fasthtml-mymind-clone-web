# fasthtml-mymind-clone-web

A hypermedia card wall that borrows every byte of data from a sibling API.

**Reviewed 2026-11-27** · 2026-06-29 → 2026-08-20 · 12 commits

- **What it is** — server-rendered FastHTML client for the mymind constellation, with HTMX swaps and no local database
- **Focus** — proving a save-and-browse content wall works without a React build step
- **Learning outcome** — keeping auth, enrichment polling, search and graph behind one generated OpenAPI seam
- **Innovation** — the Surreal JWT lives in a server session behind HttpOnly, so the browser never holds a token
- **Build** — 52 days, 12 commits

## Screenshots / evidence

No captured visual surface — E2E flows passed without committed browser captures.

## Run

```sh
cp .env.example .env
uv sync --extra dev
uv run uvicorn app.main:app --reload --port 5001
uv run pytest tests --ignore=tests/e2e
```

## Details

- `app/mymind_client/` is vendored generated code; regeneration is pinned to openapi-python-client 0.29.0
- Playwright E2E spins up an in-memory fake API, so no live backend is needed
