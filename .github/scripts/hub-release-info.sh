#!/usr/bin/env bash
# Works out which version and tag a release run is about, and prints key=value lines
# (the workflow appends them to $GITHUB_OUTPUT).
# Usage: hub-release-info.sh <slug> <tag> <kind>
#   <tag>   an existing tag (pushed tag or published release): vX.Y.Z[-beta.N|-alpha.N|-test.N], or empty
#   <kind>  release | beta | alpha | test, used only when <tag> is empty ("Run workflow"):
#           the tag is built from mod_version in gradle.properties; the number N counts up by itself
# Every tag ends with +<minecraft_version> (MrCrayfish style: v1.2.0+1.21.1, v1.2.0-beta.2+1.21.1), so
# branches for different Minecraft versions never collide. The tag must match mod_version and
# minecraft_version in gradle.properties, or the run stops.
# Output: tag, version, publish, version_type, hub_tag (<slug>-v<version>, the tag in the hub),
#         tag_exists (true when the tag is already in this repository)
# Switches for a project whose build does not fit that (all optional, set as env in release.yml):
#   TAG_MC_SUFFIX=false   no +<minecraft_version> in the tag (one release holds jars for many Minecraft versions,
#                         like fallout-gunpack: v0.2.1); minecraft_version is then not needed
#   VERSION_COMMAND=...   a command that prints the version instead of mod_version in gradle.properties
#                         (for example: python multiversion/build.py version)
# GRADLE_PROPERTIES overrides the properties file (used by the tests).
set -euo pipefail

slug="${1:-}"
tag="${2:-}"
kind="${3:-}"
props="${GRADLE_PROPERTIES:-gradle.properties}"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

fail() { echo "$1" >&2; exit 1; }

[[ "$slug" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || fail "Mod slug '$slug' is not valid (lower case letters, digits and dashes)."
use_suffix="${TAG_MC_SUFFIX:-true}"
[ "$use_suffix" = true ] || [ "$use_suffix" = false ] || fail "TAG_MC_SUFFIX must be true or false, found '$use_suffix'."

if [ -n "${VERSION_COMMAND:-}" ]; then
  mod_version=$(bash -c "$VERSION_COMMAND" 2>/dev/null | head -n1 | tr -d '[:space:]' || true)
  version_source="the output of '$VERSION_COMMAND'"
else
  [ -f "$props" ] || fail "There is no $props."
  mod_version=$(grep -E '^mod_version[[:space:]]*=' "$props" | head -n1 | cut -d= -f2- | tr -d '[:space:]' || true)
  version_source="mod_version in $props"
fi
[[ "$mod_version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || fail "The version ($version_source) must look like 1.2.3, found '$mod_version'."

minecraft=""
sfx=""
if [ "$use_suffix" = true ]; then
  [ -f "$props" ] || fail "There is no $props."
  minecraft=$(grep -E '^minecraft_version[[:space:]]*=' "$props" | head -n1 | cut -d= -f2- | tr -d '[:space:]' || true)
  [[ "$minecraft" =~ ^[0-9A-Za-z.]+$ ]] || fail "minecraft_version in $props is missing or has odd characters, found '$minecraft'."
  sfx="+$minecraft"
fi

if [ -z "$tag" ]; then
  case "$kind" in
    release) tag="v$mod_version$sfx" ;;
    beta|alpha|test)
      last=$(git tag --list "v$mod_version-$kind.*$sfx" | sed "s/^v$mod_version-$kind\.//;s/$sfx\$//" | grep -E '^[0-9]+$' | sort -n | tail -n1 || true)
      tag="v$mod_version-$kind.$(( ${last:-0} + 1 ))$sfx" ;;
    *) fail "Kind '$kind' is not allowed. Use release, beta, alpha or test." ;;
  esac
fi

info=$(bash "$here/release-info.sh" "$tag")
get() { echo "$info" | grep "^$1=" | cut -d= -f2-; }
version=$(get version)

if [ "${version%%[-+]*}" != "$mod_version" ]; then
  fail "Tag $tag does not match the version $mod_version ($version_source). Change one of them."
fi
if [ "$use_suffix" = true ]; then
  if [ "${version##*+}" != "$minecraft" ] || [[ "$version" != *+* ]]; then
    fail "Tag $tag must end with +$minecraft (minecraft_version in $props), for example v$mod_version+$minecraft."
  fi
elif [[ "$version" == *+* ]]; then
  fail "Tag $tag must not have a +suffix here (TAG_MC_SUFFIX=false), for example v$mod_version."
fi

if git rev-parse -q --verify "refs/tags/$tag" >/dev/null; then tag_exists=true; else tag_exists=false; fi

echo "tag=$tag"
echo "version=$version"
echo "publish=$(get publish)"
echo "version_type=$(get version_type)"
echo "hub_tag=$slug-v$version"
echo "tag_exists=$tag_exists"
