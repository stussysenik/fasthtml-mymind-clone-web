# Spec Delta: card-capture

## ADDED Requirements

### Requirement: Optimistic save
The app SHALL let the user save a new card (URL or note) via `POST /v1/cards` and
SHALL render the created card immediately, without waiting for enrichment.

#### Scenario: Save a URL
- **WHEN** the user submits a URL to save
- **THEN** the app calls `cards.create`, receives the card with
  `enrichment_status: 'pending'`, and renders it on the wall at once

#### Scenario: Save a note
- **WHEN** the user submits a free-text note
- **THEN** the app creates a `note` card and renders it immediately

### Requirement: Enrichment completes via polling
For a card whose `enrichment_status` is `pending`, the app SHALL poll
`GET /v1/cards/:id` and SHALL swap in the enriched card once the status is no longer
`pending`, then stop polling. The app SHALL NOT run any enrichment logic itself.

#### Scenario: Preview fills in
- **WHEN** a pending card is on the wall
- **THEN** the app polls the card on an interval and, once
  `enrichment_status != 'pending'`, replaces the placeholder with the enriched card
  and stops polling

#### Scenario: No client-side enrichment
- **WHEN** the repository is inspected
- **THEN** it contains no scrape, Open Graph, or model-enrichment code and no
  workflow/orchestration runtime
