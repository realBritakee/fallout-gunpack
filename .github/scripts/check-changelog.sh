#!/usr/bin/env bash
# Checks that CHANGELOG.md has a section "## [<mod_version>]" with text.
# Usage: check-changelog.sh <version> <version_type> [changelog file]
#   <version>       the release version, for example 1.1.3 or 1.1.3-test.1+1.21.1 (suffixes are ignored)
#   <version_type>  release, beta, alpha or none (a test run), as printed by hub-release-info.sh
# A real release (version_type release) stops when the section is missing, so the version in
# gradle.properties and the changelog heading cannot drift apart. Every other run only prints a
# GitHub warning, because notes for a beta or a test may still come from "Unreleased" or the commits.
set -euo pipefail

version="${1:-}"
version_type="${2:-}"
file="${3:-CHANGELOG.md}"
[ -n "$version" ] && [ -n "$version_type" ] || { echo "Usage: check-changelog.sh <version> <version_type> [file]" >&2; exit 1; }

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if bash "$here/read-changelog.sh" --exact "$version" "$file" >/dev/null 2>&1; then
  echo "CHANGELOG has a section for ${version%%[-+]*}."
  exit 0
fi

message="CHANGELOG.md has no text under \"## [${version%%[-+]*}]\". Raise the heading together with mod_version in gradle.properties."
if [ "$version_type" = "release" ]; then
  echo "::error::$message" >&2
  exit 1
fi
echo "::warning::$message"
