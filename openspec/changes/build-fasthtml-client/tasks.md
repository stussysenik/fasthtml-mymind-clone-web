# Tasks — Build the FastHTML mymind client

Ordered by dependency. Each phase is independently buildable and verifiable.
`[ ]` = not started. Conventional Commits from the first commit.

## Phase 0 — Scaffold & toolchain
- [x] 0.1 Python project: `uv` (or `pip` + `pyproject.toml`), pin `python-fasthtml`,
  `monsterui`, `httpx`, `pytest`, `playwright`, `openapi-python-client`.
- [x] 0.2 `.env.example` with `MYMIND_API_BASE`, `SESSION_SECRET`; `app/config.py`
  reads them; fail fast if `MYMIND_API_BASE` is unset. **Verified: import raises ConfigError when unset.**
- [x] 0.3 Minimal `app/main.py` serving a health route; `python app/main.py` boots
  and `GET /healthz` returns 200. **Verified: curl → 200 `{"status":"ok"}`.**
- [x] 0.4 Conventional Commits + `semantic-release` config mirrored from
  `laravel-mymind-clone-web`; **verified: dry-run reports next version `1.0.0`**
  (real GitHub release gated via `workflow_dispatch`, see Phase 8.2).
- [x] 0.5 `Dockerfile` builds and runs the app. **Written (uv multi-stage); `docker`
  is not installed in this environment, so the build was not run here.**

## Phase 1 — API client seam (`api-client`)
- [x] 1.1 Generate the client from the API's OpenAPI. **Required adding response
  schemas to 6 un-annotated mymind-api routes first (the doc was invalid for the
  generator); then generated `app/mymind_client`, committed it + the snapshot, pinned
  the generator (0.29.0), and added `scripts/generate_client.sh`.**
- [x] 1.2 `app/api.py` thin async wrapper: one function per endpoint; injects
  `Authorization: Bearer <jwt>`; returns plain dicts; raises typed `ApiError` on non-2xx.
- [x] 1.3 Unit-test the seam against a mocked transport (`respx`): header injection,
  query mapping, body mapping, error mapping. **Verified: 10 tests green.**

## Phase 2 — Auth & session (`auth-session`)
- [x] 2.1 Login + signup pages (MonsterUI forms) POSTing to handlers that call the
  seam's `auth_signin`/`auth_signup`.
- [x] 2.2 Session: JWT held server-side keyed by an opaque sid in an
  `HttpOnly`/`Secure`/`SameSite=Lax` signed cookie; `Beforeware` fails closed and
  redirects unauthenticated requests to `/login`.
- [x] 2.3 Logout clears the session. **Verified: 6 pytest (fail-closed redirect,
  session establish, error re-render, logout). Playwright signup→land→logout in 8.x.**

## Phase 3 — The wall (`card-feed`)
- [x] 3.1 `GET /` renders the masonry wall from `cards.list(view='active')`; card
  component per `type` (image-forward vs text-forward), sparse-safe, tasteful empty state.
- [x] 3.2 Custom Tailwind CSS-columns masonry; responsive (1→4 columns mobile→desktop).
- [x] 3.3 View switch (active/archived/trash) as a query param, server-rendered
  (trash→deleted). **Verified: 5 pytest render cards/empty/switch; Playwright in 8.x.**

## Phase 4 — Capture (`card-capture`)
- [x] 4.1 Save form (URL→article / text→note) → handler calls `cards.create`; active
  wall re-renders immediately so the new pending card appears at once.
- [x] 4.2 HTMX poll fragment: pending cards `hx-trigger="every 2s"` →
  `GET /cards/:id/poll`; swaps the enriched card and drops the trigger when
  `enrichment_status != 'pending'`. **Verified: 5 pytest; Playwright fill-in in 8.x.**

## Phase 5 — Lifecycle (`card-lifecycle`)
- [x] 5.1 Archive / restore / soft-delete as HTMX POSTs; each removes the card from
  the current view in place (outerHTML→empty), reappearing in its destination view.
- [x] 5.2 **Verified: 4 pytest map each action to the right endpoint (delete uses the
  DELETE verb) and confirm in-place removal; Playwright round-trip in 8.x.**

## Phase 6 — Search (`search`)
- [x] 6.1 Nav search input with `hx-trigger="keyup changed delay:300ms"` →
  `GET /search?q=` → results swapped into `#wall`; empty/whitespace query shows the wall.
- [x] 6.2 **Verified: 3 pytest (results render, empty restores wall with no blank
  API call, whitespace handled); Playwright type→filter in 8.x.**

## Phase 7 — Graph (`graph-view`)
- [x] 7.1 `GET /graph`: fetch `graph.get()`, render nodes + `related` edges as a
  server-rendered SVG (circular layout, no JS, no client-side graph computation).
- [x] 7.2 **Verified: 4 pytest (nodes+edges render, dangling edges dropped, empty
  state, opt-in fetch); Playwright open-view in 8.x.**

## Phase 8 — Harden & ship
- [x] 8.1 a11y pass (keyboard-reachable button actions + focus-visible, labelled
  search, `aria-current` views, responsive 1→4 columns); README documents the
  shared-backend dependency and run/deploy steps. **Verified: 5 browser E2E flows
  pass with a no-uncaught-JS-error assertion.**
- [x] 8.2 CI: `ruff` + `pytest` + Playwright E2E on PR; release workflow present but
  gated to `workflow_dispatch`. **Verified: ruff clean, 42 tests green locally.**
- [~] 8.3 Deploy v1 to the free-tier host. **`fly.toml` + Dockerfile written; NOT run
  here — no `docker`/Fly CLI and no live `mymind-api` with DB credentials in this
  environment. This is the remaining manual step (see README → Deploy).**
