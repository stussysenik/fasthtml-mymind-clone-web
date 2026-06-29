#!/usr/bin/env bash
# Regenerate app/mymind_client from mymind-api's OpenAPI document.
#
# The seam (app/api.py) is the only thing the app imports; this generated package
# sits behind it. Regenerate whenever the mymind-api contract changes, then adjust
# app/api.py if a shape moved — pages/components never need to change.
#
# Usage:
#   MYMIND_API_BASE=https://api.example.com ./scripts/generate_client.sh   # from a live API
#   ./scripts/generate_client.sh                                           # from the committed snapshot
#
# Pinned generator: openapi-python-client==0.29.0 (see pyproject.toml).
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$(pwd)"
SNAPSHOT="$ROOT/openapi/mymind-openapi.json"
OUT="$ROOT/app/mymind_client"

if [[ -n "${MYMIND_API_BASE:-}" ]]; then
  echo "→ refreshing snapshot from live API: ${MYMIND_API_BASE%/}/openapi/json"
  curl -fsS "${MYMIND_API_BASE%/}/openapi/json" -o "$SNAPSHOT"
fi

WORK="$(mktemp -d)"
( cd "$WORK" && uv run --project "$ROOT" openapi-python-client generate \
    --path "$SNAPSHOT" --meta none --output-path ./out )

rm -rf "$OUT" && mkdir -p "$OUT"
cp -R "$WORK/out/." "$OUT"/
rm -rf "$OUT/.ruff_cache" "$WORK"

# Post-process: the generator omits the `Unset` import in api modules whose body
# is a multi-content-type union (json/form/multipart). Deferring annotation
# evaluation fixes the resulting NameError without hand-editing generated code.
find "$OUT/api" -name '*.py' ! -name '__init__.py' -print0 | while IFS= read -r -d '' f; do
  if ! head -1 "$f" | grep -q 'from __future__ import annotations'; then
    printf 'from __future__ import annotations\n%s' "$(cat "$f")" > "$f"
  fi
done

echo "✓ regenerated $OUT"
