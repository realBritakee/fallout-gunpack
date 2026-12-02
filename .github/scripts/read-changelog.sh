#!/usr/bin/env bash
# Prints the release notes for a version. Usage: read-changelog.sh [--exact] <version> [changelog file]
# Order: the section "## [<version>]" of CHANGELOG.md (also without the "+<minecraft version>" suffix and
# without a "-test.N", "-beta.N" or "-alpha.N" suffix, so a test run shows the real notes), then
# "## [Unreleased]", then the commit subjects since the last tag (at most 50). Never prints nothing.
# --exact: print only the section of the version without any suffix; exit 1 when it is missing or empty.
set -euo pipefail

exact=false
if [ "${1:-}" = "--exact" ]; then exact=true; shift; fi
version="${1:-}"
file="${2:-CHANGELOG.md}"
[ -n "$version" ] || { echo "Usage: read-changelog.sh [--exact] <version> [file]" >&2; exit 1; }

section() { # heading text -> body of that section, empty when missing
  [ -f "$file" ] || return 0
  awk -v h="$1" '
    /^## / { on = (index($0, "## [" h "]") == 1); next }
    on { print }
  ' "$file"
}

has_text() { [ -n "$(printf '%s' "$1" | tr -d '[:space:]')" ]; }

base="${version%%[-+]*}"
headings=("$version" "${version%%+*}" "$base" "Unreleased")
if [ "$exact" = true ]; then headings=("$base"); fi

for heading in "${headings[@]}"; do
  body=$(section "$heading")
  if has_text "$body"; then printf '%s\n' "$body" | awk 'NF { started = 1; while (blank-- > 0) print ""; blank = 0; print; next } started { blank++ }'; exit 0; fi
done

[ "$exact" = false ] || { echo "CHANGELOG has no text under \"## [$base]\"." >&2; exit 1; }

last=$(git describe --tags --abbrev=0 2>/dev/null || true)
range="${last:+$last..}HEAD"
commits=$(git log "$range" --no-merges --pretty='- %s' -n 50 2>/dev/null || true)
if has_text "$commits"; then printf '%s\n' "$commits"; else echo "No changelog entry for $version."; fi
