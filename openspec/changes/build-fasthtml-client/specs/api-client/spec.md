# Spec Delta: api-client

## ADDED Requirements

### Requirement: Shared API is the sole data source
The app SHALL read and write all card, search, and graph data exclusively through
`mymind-api`, and SHALL NOT contain any database connection, query logic, or
database credentials.

#### Scenario: Data flows through the API
- **WHEN** the app loads, creates, or mutates card/search/graph data
- **THEN** the request is issued to `mymind-api` and no SurrealDB connection is
  opened from within this repo

#### Scenario: No local data layer exists
- **WHEN** the repository is inspected
- **THEN** there is no database driver dependency and no SurrealQL or query code

### Requirement: Generated client behind one seam
The app SHALL consume the API through a client generated from the API's OpenAPI
document (`GET /openapi/json`) by `openapi-python-client`, wrapped in a single async
module. Pages and components SHALL NOT call `httpx` or the generated package
directly.

#### Scenario: Calls go through the seam
- **WHEN** any route or component needs API data
- **THEN** it calls a function on the wrapper seam, not `httpx` or the generated
  client directly

#### Scenario: Contract regeneration is localized
- **WHEN** the `mymind-api` contract changes
- **THEN** the client is regenerated and only the seam is adjusted, with no change
  required in calling pages or components

### Requirement: Errors are typed and surfaced
The seam SHALL raise a typed error on any non-2xx API response carrying the status
and message, rather than returning a malformed value.

#### Scenario: Non-2xx becomes a typed error
- **WHEN** the API returns a 4xx or 5xx response
- **THEN** the seam raises a typed error the caller can handle, and does not return
  partial or malformed data
