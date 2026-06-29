# Design — Build the FastHTML mymind client

## Context
Greenfield repo, sixth member of the mymind constellation. The architecture is
fixed by the constellation rules (thin client, contract owned by `mymind-api`); the
design work is choosing the Python/hypermedia realizations of those rules and the
boundaries between them.

## Key decisions

### 1. FastHTML over Reflex
Reflex compiles Python to a React SPA — it would be a fourth React-under-the-hood
clone. FastHTML renders HTML on the server and uses HTMX for interactivity, which
is a paradigm the constellation does not yet have. The masonry-wall product (save,
browse, search) fits hypermedia well: fast first paint, SEO-friendly, graceful
degradation. Decision: **FastHTML**.

### 2. Consume the contract via a generated OpenAPI client
The API splits consumers into two lanes: TS stacks use the Eden typed client;
non-TS stacks (Swift, Laravel) generate from the OpenAPI document. Python is in the
second lane — Eden is TypeScript-only. We generate a typed client with
`openapi-python-client` from `GET /openapi/json` and wrap it in one thin async
`httpx`-backed module (`app/api.py`). Pages/components depend on that seam, never on
`httpx` or the generated package directly, so a contract change is absorbed in one
place (regenerate + adjust the seam). A hand-rolled client was rejected: it
re-describes the contract by hand and drifts. The seam is the only place that knows
the API exists.

### 3. Auth = server session + HttpOnly cookie
Thin clients can't mint a JWT against Surreal directly, so login/signup POST to
`/v1/auth/signin|signup` and receive `{token}`. We keep that JWT in a server-side
session (FastHTML `Beforeware` + signed session) keyed by an `HttpOnly`, `Secure`,
`SameSite=Lax` cookie — the token never reaches client JS. `Beforeware` attaches the
token to the request context; the API seam reads it and sets the `Authorization`
header. No token, no data request (fail closed) — protected routes redirect to
login. This is the "set up once, never revisit" choice; storing the raw JWT in a
cookie was rejected as the worse-aging option.

### 4. Optimistic capture without orchestration
`POST /v1/cards` is already optimistic server-side: it returns immediately with
`enrichment_status: 'pending'` and enqueues enrichment inside the API. The frontend
mirrors this: it renders the new card instantly, then HTMX `hx-trigger="every 2s"`
polls a small fragment route that calls `GET /v1/cards/:id`; once
`enrichment_status != 'pending'`, the fragment renders the enriched card and stops
polling (HTMX `hx-swap` replacing the polling node). No Temporal, no client-side
queue — the durability already lives in `mymind-api`. SSE is a viable alternative
if the API later exposes a stream; polling is chosen for v1 because it needs nothing
new from the API.

### 5. Rendering & state model
`UI = f(state)`. Routes fetch immutable card data from the seam and render
components (pure functions of data) with MonsterUI + custom Tailwind. Interactivity
is HTMX intents (save, search, archive, restore, delete, poll) that return HTML
fragments. There is no client store; the server response is the state. Card "view"
(active/archived/trash) is a query param, not client state.

### 6. Release: accrue toward v1, publish later
Conventional Commits from commit #1 make the next version always computable.
`semantic-release` config mirrors `laravel-mymind-clone-web` and is proven with a
local `--dry-run` (we do not trust a copied pipeline blindly — binary truth). The
GitHub release job is present but gated (manual `workflow_dispatch` / a `release`
branch condition) so no release is published until v1 is intentionally cut; commits
keep accruing toward the computed version in the meantime.

## Risks / trade-offs
- **Polling cost**: per-card 2s polling during enrichment is fine at one user's save
  rate; if the wall ever bulk-imports, switch the pending cards to a single batched
  poll or SSE. Logged, not pre-optimized.
- **OpenAPI generator drift**: `openapi-python-client` output shape can change across
  versions; the wrapper seam isolates callers from it. Pin the generator version.
- **MonsterUI lock-in**: components are MonsterUI; the masonry grid is hand-Tailwind
  to avoid depending on the lib for the one bespoke layout.
