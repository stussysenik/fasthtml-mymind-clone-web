# Build the FastHTML mymind client

## Why
The mymind constellation has the same app across Next, Nuxt, Redwood, Swift, and
Laravel — every frontend a thin client of the shared `mymind-api` (Elysia + Bun +
SurrealDB Cloud). This repo adds the **FastHTML** (Python, hypermedia/HTMX) member:
a genuinely different paradigm from the React/TS clones — server-rendered HTML over
the wire — proving the same product and the same one-definition contract hold in a
non-React, non-TypeScript stack.

It is greenfield. There is no local data layer to remove (unlike the nuxt
`consume-mymind-api` change); the work is to stand up a thin FastHTML client that
consumes the existing API surface end to end.

## What Changes
- **NEW** a FastHTML application that renders the full mymind experience: a masonry
  card wall, save, search, card lifecycle (archive/restore/trash), and a related-
  cards graph view.
- **NEW** a single API-client seam generated from `mymind-api`'s OpenAPI document
  (`openapi-python-client` against `GET /openapi/json`), wrapped in a thin async
  `httpx` module. Pages and components never touch HTTP directly.
- **NEW** auth: signup/signin call the API's `/v1/auth/*` routes; the minted Surreal
  JWT is held in a server-side session behind an `HttpOnly` cookie and sent as
  `Authorization: Bearer <jwt>` on every data request. The app fails closed without
  a valid token.
- **NEW** optimistic capture: `POST /v1/cards` returns immediately with
  `enrichment_status: 'pending'`; the new card renders at once and HTMX polls
  `GET /v1/cards/:id` until enrichment completes, then swaps in the enriched preview.
  No enrichment logic and no orchestration (Temporal) live in this repo.
- **NEW** UI built with MonsterUI (Tailwind + DaisyUI) plus custom Tailwind for the
  masonry grid and the card aesthetic.
- **NEW** release automation: Conventional Commits from commit #1 and a
  `semantic-release` config (mirroring `laravel-mymind-clone-web`), verified by a
  local dry-run. The GitHub release workflow is gated off `main` until v1 is cut, so
  commits accrue toward the version without publishing a release yet.
- **NEW** Dockerfile and a host-agnostic deploy path (free-tier container host for
  v1; Hetzner as the upgrade path).

## Impact
- Affected specs (all ADDED): `api-client`, `auth-session`, `card-feed`,
  `card-capture`, `card-lifecycle`, `search`, `graph-view`, `release-automation`.
- Depends on `mymind-api` serving its OpenAPI document at `GET /openapi/json` and
  the `/v1` surface described in `project.md`. No upstream API change is required.
- This repo gains exactly one outbound dependency (the API base URL) and zero
  database credentials.
- Out of scope: enrichment/scrape pipeline (owned by `mymind-api`), any Temporal/
  durable-orchestration work, and inline card editing beyond the PATCH the API
  already exposes (deferred to a later change).
