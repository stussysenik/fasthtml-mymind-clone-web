# Spec Delta: search

## ADDED Requirements

### Requirement: Keyword search via the API
The app SHALL provide keyword search served by `GET /v1/search?q=`, rendering the
returned cards. The app SHALL NOT perform search filtering locally.

#### Scenario: Search returns results
- **WHEN** the user enters a non-empty query
- **THEN** the app calls `search(q)` and renders the returned cards as a results set

#### Scenario: Empty query restores the wall
- **WHEN** the query is cleared to empty
- **THEN** the app shows the active wall rather than calling search with an empty
  query

### Requirement: Live, debounced search
Search SHALL update as the user types, debounced, returning an HTML fragment.

#### Scenario: Typing updates results
- **WHEN** the user types in the search field
- **THEN** after a short debounce the app issues the search and swaps the results
  fragment in place without a full page reload
