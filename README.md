# fasthtml-mymind-clone-web

**The FastHTML member of the mymind constellation.** One app, re-implemented across
many stacks — Next, Nuxt, Redwood, Swift, Laravel, and now **FastHTML** (Python,
hypermedia / HTMX). The frontends are the showcase; the data layer is written
exactly once, in the shared [`mymind-api`](../mymind-api) service.

This repo is a **thin client**. It holds no database handle, no query logic, and no
credentials beyond an API base URL. All card / search / graph data and all identity
live in `mymind-api` (Elysia + Bun + SurrealDB Cloud).

```
                 ┌──────────────────────────────────────────┐
                 │  mymind-api  (Elysia · Bun · SurrealDB)   │
                 │  • owns data + identity + enrichment      │
                 │  • OpenAPI at GET /openapi/json           │
                 └───────────────────┬──────────────────────┘
   Eden (TS stacks)                  │            OpenAPI (Swift, Laravel, **FastHTML**)
        ┌──────────┬─────────────────┼──────────────┬───────────────┐
     next-app   nuxt-app         redwood-app     swift-clone   **fasthtml-clone** ◀ this repo
```

## Why FastHTML (not Reflex)
Reflex compiles Python to a React SPA — it would be a fourth React-under-the-hood
clone. FastHTML renders HTML on the server and uses HTMX for interactivity: a
genuinely different paradigm the constellation didn't have. A save-and-browse
content wall fits hypermedia well — fast first paint, SEO-friendly, graceful
degradation.

## Stack
| Concern | Choice |
|---|---|
| Framework | **FastHTML** (Answer.AI) — server-rendered HTML + HTMX |
| UI | **MonsterUI** (Tailwind + DaisyUI) + custom Tailwind for the masonry wall |
| API client | Generated from `mymind-api`'s OpenAPI (`openapi-python-client`), behind one async `httpx` seam |
| Auth | API signin/signup → Surreal JWT in a **server session** behind an `HttpOnly` cookie |
| Enrichment | **None here** — owned by `mymind-api`; the optimistic "preview fills in" feel is HTMX polling on `enrichment_status` |
| Tests | **pytest** (unit/integration) + **Playwright** (browser/E2E) |
| Release | Conventional Commits + **semantic-release** (gated until v1) |
| Deploy | Dockerized; v1 on a free-tier container host (Fly.io), Hetzner as upgrade path |

## The contract it consumes — `/v1`
| Method | Path | Purpose |
|---|---|---|
| POST | `/v1/auth/signup` · `/signin` | mint Surreal JWT (`{token}`) — only unauth routes |
| GET | `/v1/cards?view=active\|archived\|deleted&type&tag&limit&offset` | `{cards, total}` |
| POST | `/v1/cards` | create (returns immediately, `enrichment_status: 'pending'`) |
| GET | `/v1/cards/:id` | fetch one (polled until enrichment completes) |
| PATCH | `/v1/cards/:id` | update title/content/tags |
| DELETE | `/v1/cards/:id` | soft-delete |
| POST | `/v1/cards/:id/archive` · `/restore` | lifecycle |
| GET | `/v1/search?q=` | keyword search → `{cards}` |
| GET | `/v1/graph` | `{nodes, edges}` |

Every `/v1` route except auth requires `Authorization: Bearer <surreal-jwt>`.

## Development
> Requires a running `mymind-api` (see its README) and Python 3.12+.

```bash
cp .env.example .env          # set MYMIND_API_BASE (and SESSION_SECRET for prod)
uv sync --extra dev           # install dependencies
uv run uvicorn app.main:app --reload --port 5001   # → http://localhost:5001
```

The typed API client (`app/mymind_client/`) is **vendored** — you don't regenerate
it to run. Regenerate only when the `mymind-api` contract changes:

```bash
MYMIND_API_BASE=https://your-api ./scripts/generate_client.sh   # from a live API
./scripts/generate_client.sh                                    # from the committed snapshot
```

### Testing
```bash
uv run pytest tests --ignore=tests/e2e   # unit + integration (mocked API seam)
uv run ruff check app tests              # lint
uv run playwright install chromium       # one-time, for E2E
uv run pytest tests/e2e                  # browser E2E — self-contained, spins up an
                                         # in-memory fake API (no live mymind-api needed)
```

## Architecture rules (constellation invariants)
- **Thin client.** Never open a DB connection, never hand-write a query, never hold
  DB credentials. If logic belongs to data, it belongs to `mymind-api`.
- **Fail closed.** With no valid JWT, the app issues no data request; it surfaces an
  unauthenticated state.
- **One client seam.** All HTTP goes through `app/api.py`; pages and components never
  touch `httpx` or the generated client directly.
- **UI = f(state).** Components render data and dispatch HTMX intents; transforms and
  business logic live in isolated, testable modules.

## Spec-driven
Work is driven through [OpenSpec](https://github.com/Fission-AI/OpenSpec) (the same
`Fission-AI/OpenSpec` used across the constellation). See
`openspec/changes/build-fasthtml-client/` for the active proposal, design, tasks,
and per-capability spec deltas.

```bash
openspec list                                   # active changes
openspec show build-fasthtml-client             # this change
openspec validate build-fasthtml-client --strict
```

## Deploy
Dockerized and host-agnostic. The image honours `$PORT` (Fly.io sets it) and serves
`/healthz` for health checks. `fly.toml` targets a free-tier container; set the
secrets first:

```bash
fly launch --no-deploy                 # uses the committed fly.toml
fly secrets set MYMIND_API_BASE=https://your-mymind-api SESSION_SECRET=$(python -c "import secrets;print(secrets.token_hex(32))")
fly deploy
```

The app holds no database credentials, so a single instance on the free tier is
enough; scale out only after moving the session store (see `app/session.py`) to a
shared backend.

## Status
The full app is built and verified against the contract: scaffold → API client →
auth → wall → capture → lifecycle → search → graph → harden. **42 tests green**
(37 unit/integration via a mocked seam + 5 browser E2E flows) plus a clean `ruff`
lint; the `docker` build and live deploy are the remaining manual steps. v1 is not
yet released; commits
accrue toward it via Conventional Commits and the gated release workflow.
