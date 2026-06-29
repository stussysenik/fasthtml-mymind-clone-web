# Spec Delta: card-lifecycle

## ADDED Requirements

### Requirement: Archive, restore, and soft-delete
The app SHALL let the user archive, restore, and soft-delete a card via the
corresponding API endpoints, and SHALL reflect the change in the rendered views.

#### Scenario: Archive a card
- **WHEN** the user archives a card from the active wall
- **THEN** the app calls `POST /v1/cards/:id/archive` and the card leaves the active
  view and appears in the archived view

#### Scenario: Restore a card
- **WHEN** the user restores an archived or trashed card
- **THEN** the app calls `POST /v1/cards/:id/restore` and the card re-enters the
  active view

#### Scenario: Soft-delete a card
- **WHEN** the user deletes a card
- **THEN** the app calls `DELETE /v1/cards/:id` and the card moves to the trash view
  rather than being destroyed

### Requirement: Actions update the view in place
Each lifecycle action SHALL return an HTML fragment that updates the affected
portion of the page without a full reload.

#### Scenario: In-place update
- **WHEN** the user performs a lifecycle action
- **THEN** the wall updates in place via an HTMX swap, leaving the rest of the page
  intact
