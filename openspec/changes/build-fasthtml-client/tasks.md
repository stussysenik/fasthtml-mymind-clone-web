# Tasks — Build the FastHTML mymind client

Ordered by dependency. Each phase is independently buildable and verifiable.
`[ ]` = not started. Conventional Commits from the first commit.

## Phase 0 — Scaffold & toolchain
- [ ] 0.1 Python project: `uv` (or `pip` + `pyproject.toml`), pin `python-fasthtml`,
  `monsterui`, `httpx`, `pytest`, `playwright`, `openapi-python-client`.
- [ ] 0.2 `.env.example` with `MYMIND_API_BASE`, `SESSION_SECRET`; `app/config.py`
  reads them; fail fast if `MYMIND_API_BASE` is unset.
- [ ] 0.3 Minimal `app/main.py` serving a health route; `python app/main.py` boots
  and `GET /healthz` returns 200. **Verify: curl the route.**
- [ ] 0.4 Conventional Commits + `semantic-release` config mirrored from
  `laravel-mymind-clone-web`; **verify with `npx semantic-release --dry-run`** that a
  version is computed (gate the real GitHub release until v1).
- [ ] 0.5 `Dockerfile` builds and runs the app; **verify: `docker build` + container
  serves `/healthz`.**

## Phase 1 — API client seam (`api-client`)
- [ ] 1.1 Generate the client from the API's OpenAPI: `openapi-python-client generate
  --url "$MYMIND_API_BASE/openapi/json"`; commit the generated package, pin generator.
- [ ] 1.2 `app/api.py` thin async wrapper: one function per endpoint we use; injects
  `Authorization: Bearer <jwt>`; raises a typed error on non-2xx.
- [ ] 1.3 Unit-test the seam against a mocked transport (`respx`/`httpx.MockTransport`):
  header injection, query mapping, error mapping. **Verify: `pytest` green.**

## Phase 2 — Auth & session (`auth-session`)
- [ ] 2.1 Login + signup pages (MonsterUI forms) POSTing to handlers that call the
  seam's `auth_signin`/`auth_signup`.
- [ ] 2.2 Session: store the JWT server-side behind an `HttpOnly`/`Secure`/`SameSite`
  cookie; `Beforeware` attaches it and redirects unauthenticated requests to `/login`.
- [ ] 2.3 Logout clears the session. **Verify: pytest for fail-closed redirect +
  Playwright signup→land→logout flow.**

## Phase 3 — The wall (`card-feed`)
- [ ] 3.1 `GET /` renders the masonry wall from `cards.list(view='active')`; card
  component per `type` (article/image/note/...), with a tasteful empty state.
- [ ] 3.2 Custom Tailwind masonry layout; responsive (mobile→desktop columns).
- [ ] 3.3 View switch (active/archived/trash) as a query param, server-rendered.
  **Verify: pytest renders cards from a mocked seam; Playwright sees the grid.**

## Phase 4 — Capture (`card-capture`)
- [ ] 4.1 Save form (URL/note) → handler calls `cards.create`; new card renders
  immediately (optimistic).
- [ ] 4.2 HTMX poll fragment: pending cards `hx-trigger="every 2s"` → `GET /cards/:id`
  fragment; stop and swap enriched card when `enrichment_status != 'pending'`.
  **Verify: Playwright saves a URL and observes the preview fill in (mocked or live API).**

## Phase 5 — Lifecycle (`card-lifecycle`)
- [ ] 5.1 Archive / restore / soft-delete actions as HTMX requests returning the
  updated wall fragment; card leaves/enters the correct view.
- [ ] 5.2 **Verify: pytest maps each action to the right endpoint; Playwright
  archive→restore round-trip.**

## Phase 6 — Search (`search`)
- [ ] 6.1 Search input with HTMX `hx-trigger="keyup changed delay:300ms"` →
  `GET /search?q=` → results fragment; empty query shows the wall.
- [ ] 6.2 **Verify: pytest result rendering; Playwright type→see filtered results.**

## Phase 7 — Graph (`graph-view`)
- [ ] 7.1 `GET /graph` view: fetch `graph.get()`, render nodes + `related` edges
  (lightweight client lib or SVG; server supplies the data).
- [ ] 7.2 **Verify: pytest passes graph data through; Playwright opens the view and
  renders nodes.**

## Phase 8 — Harden & ship
- [ ] 8.1 a11y + responsive pass (keyboard nav, focus states, contrast); README.md
  documents the shared-backend dependency and run/deploy steps.
- [ ] 8.2 CI: `pytest` + Playwright + lint on PR; release workflow present but gated.
- [ ] 8.3 Deploy v1 to the free-tier host; **verify: live URL serves the wall against
  the real `mymind-api`.**
