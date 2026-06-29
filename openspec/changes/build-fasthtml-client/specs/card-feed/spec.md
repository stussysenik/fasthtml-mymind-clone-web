# Spec Delta: card-feed

## ADDED Requirements

### Requirement: Masonry wall of cards
The app SHALL render the user's cards as a responsive masonry wall, fetched from
`GET /v1/cards` for the selected view, newest first.

#### Scenario: Active wall loads
- **WHEN** an authenticated user opens the home route
- **THEN** the app calls `cards.list(view='active')` and renders the returned cards
  in a masonry layout, with `total` available for display

#### Scenario: Responsive columns
- **WHEN** the viewport width changes from mobile to desktop
- **THEN** the masonry column count adapts without horizontal overflow

#### Scenario: Empty state
- **WHEN** the selected view returns zero cards
- **THEN** the app renders a tasteful empty state rather than a blank page

### Requirement: Type-aware card rendering
Each card SHALL render according to its `type` (article, image, note, product,
book, video, social, movie, audio), showing whatever enriched fields are present.

#### Scenario: Image card vs note card
- **WHEN** the wall contains an `image` card and a `note` card
- **THEN** each renders with its type-appropriate layout (e.g. image-forward vs
  text-forward)

#### Scenario: Sparse card before enrichment
- **WHEN** a card has no title/content yet (optional fields unset)
- **THEN** the card still renders without error using the fields that are present

### Requirement: View switching
The app SHALL let the user switch between active, archived, and trash views, driven
by a query parameter and rendered server-side.

#### Scenario: Switch to archived
- **WHEN** the user selects the archived view
- **THEN** the app fetches `cards.list(view='archived')` and renders that set
