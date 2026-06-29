# Spec Delta: graph-view

## ADDED Requirements

### Requirement: Related-cards graph
The app SHALL provide a graph view that renders nodes and `related` edges fetched
from `GET /v1/graph`. The graph data SHALL come entirely from the API.

#### Scenario: Graph renders nodes and edges
- **WHEN** the user opens the graph view
- **THEN** the app calls `graph.get()` and renders the returned `nodes` and `edges`

#### Scenario: Node identity
- **WHEN** a node is rendered
- **THEN** it uses the bare string `id`, `title`, and `type` provided by the API,
  with no client-side graph computation beyond layout

### Requirement: Graph is a distinct, non-blocking view
The graph SHALL be its own route and SHALL NOT block the wall, capture, or search
experiences.

#### Scenario: Graph is opt-in
- **WHEN** the user is on the wall
- **THEN** the graph is reachable as a separate view and its data is fetched only
  when that view is opened
