# Spec Delta: release-automation

## ADDED Requirements

### Requirement: Conventional Commits from the first commit
The repository SHALL use Conventional Commits from commit #1 so that the next
version is always computable from history.

#### Scenario: Commit message format
- **WHEN** a commit is made
- **THEN** its message follows the Conventional Commits format (e.g. `feat:`,
  `fix:`, `chore:`) so `semantic-release` can derive the version bump

### Requirement: semantic-release configured and verified
The repository SHALL configure `semantic-release` (mirroring
`laravel-mymind-clone-web`) and SHALL prove it computes a version via a local
`--dry-run` before the config is trusted.

#### Scenario: Dry-run computes a version
- **WHEN** `semantic-release --dry-run` is run against the commit history
- **THEN** it reports the next version it would publish without error

### Requirement: Release gated until v1
The GitHub release workflow SHALL be present but gated so that no release is
published until v1 is intentionally cut, while commits keep accruing toward the
computed version.

#### Scenario: Commits accrue without publishing
- **WHEN** commits land on `main` before v1
- **THEN** no GitHub release or tag is published automatically, and the version the
  commits would produce remains computable on demand

#### Scenario: v1 is cut deliberately
- **WHEN** v1 is ready and the release workflow is triggered
- **THEN** `semantic-release` publishes the version derived from the accumulated
  commit history
