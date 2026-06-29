# Project: fasthtml-mymind-clone-web

A FastHTML (Python, hypermedia/HTMX) re-implementation of the mymind clone — the
newest frontend in the mymind constellation. One application, many stacks (Next,
Nuxt, Redwood, Swift, Laravel, and now FastHTML); the frontends are the showcase,
the data layer is written exactly once in the shared `mymind-api` service.

This repo is a **thin client**. It holds no database handle, no query logic, and
no credentials beyond an API base URL. All card / search / graph data and all
identity live in `mymind-api` (Elysia + SurrealDB Cloud).

## Stack (locked)
- **Framework**: FastHTML (Answer.AI) — server-rendered HTML over the wire, HTMX
  for interactivity. Chosen over Reflex on purpose: a genuinely different paradigm
  from the React/TS clones, not a fourth React-under-the-hood implementation.
- **UI**: MonsterUI (FastHTML's Tailwind + DaisyUI component library) + custom
  Tailwind for the masonry card wall and card aesthetic.
- **API client**: generated from `mymind-api`'s OpenAPI document
  (`GET /openapi/json`) via `openapi-python-client`, wrapped in one thin async
  `httpx` seam. Same lane as the Swift and Laravel clients — the contract is
  defined once, on the server.
- **Auth**: API signin/signup mints a native SurrealDB JWT; the app stores it in a
  server-side session keyed by an `HttpOnly` cookie and sends it as
  `Authorization: Bearer <jwt>` on every data request.
- **Enrichment**: NONE in this repo. Card enrichment (scrape + NIM) is owned by
  `mymind-api`. The optimistic "save now, preview fills in" feel is achieved with
  HTMX polling on card `enrichment_status` — no Temporal, no second service.
- **Testing**: `pytest` (unit/integration against the client + state logic) +
  Playwright (browser/E2E of the HTMX flows).
- **Release**: Conventional Commits from commit #1; `semantic-release` computes the
  version off history. The GitHub release workflow is gated until v1 is cut, so
  commits accrue toward the version silently in the meantime.
- **Deploy**: Dockerized and host-agnostic; v1 targets a free-tier container host
  (Fly.io), with Hetzner (co-located with `mymind-api` + Surreal Cloud) as the
  family-consistent upgrade path.

## API contract (consumed, not owned) — `/v1`
| Method | Path | Purpose |
|---|---|---|
| POST | `/v1/auth/signup` · `/signin` | mint Surreal JWT (`{token}`); only unauth routes |
| GET | `/v1/cards?view=active\|archived\|deleted&type&tag&limit&offset` | `{cards, total}` |
| POST | `/v1/cards` | create (returns immediately, `enrichment_status: 'pending'`) |
| GET | `/v1/cards/:id` | fetch one (polled until enrichment completes) |
| PATCH | `/v1/cards/:id` | update title/content/tags |
| DELETE | `/v1/cards/:id` | soft-delete |
| POST | `/v1/cards/:id/archive` · `/restore` | lifecycle |
| GET | `/v1/search?q=` | keyword search → `{cards}` |
| GET | `/v1/graph` | `{nodes, edges}` |

Card types: `article, image, note, product, book, video, social, movie, audio`.
Optional fields (title/content/url/image_url) stay unset until background
enrichment fills them in.

## Conventions
- Thin client: never open a database connection, never hand-write a query, never
  hold DB credentials. If logic belongs to data, it belongs to `mymind-api`.
- Fail closed: with no valid JWT, the app does not issue a data request; it
  surfaces an unauthenticated state.
- UI = f(state): components render data and dispatch intents (HTMX requests);
  business/transform logic lives in isolated, testable modules.
- One client seam: all HTTP goes through the generated-client wrapper; pages and
  components never call `httpx` directly.
