#!/usr/bin/env bash
# Puts the release files into dist/: the jars from build/libs (no sources, javadoc or dev jars)
# and dist/targets.json, which tells the hub what each jar is for.
# A build that already wrote dist/targets.json (several jars, a pack converter) keeps its own file.
# Otherwise, for a one-jar Gradle mod, targets.json is written from gradle.properties:
#   minecraft_version        required, one or more versions separated by spaces
#   mod_loader               required: fabric, forge, neoforge or quilt
#   required_dependencies    optional, project slugs separated by spaces
#   optional_dependencies    optional, project slugs separated by spaces
# BUILD_DIR, DIST_DIR and GRADLE_PROPERTIES override the folders and file (used by the tests).
set -euo pipefail

libs="${BUILD_DIR:-build/libs}"
dist="${DIST_DIR:-dist}"
props="${GRADLE_PROPERTIES:-gradle.properties}"

fail() { echo "$1" >&2; exit 1; }

prop() { grep -E "^$1[[:space:]]*=" "$props" 2>/dev/null | head -n1 | cut -d= -f2- | sed 's/^[[:space:]]*//;s/[[:space:]]*$//' || true; }

json_list() { # "a b c" -> ["a","b","c"]
  local out="" item
  for item in $1; do out="${out:+$out,}\"$item\""; done
  printf '[%s]' "$out"
}

mkdir -p "$dist"
found=0
for jar in "$libs"/*.jar; do
  [ -e "$jar" ] || continue
  case "$jar" in *-sources.jar|*-javadoc.jar|*-dev.jar) continue ;; esac
  [ "$(cd "$libs" && pwd)" = "$(cd "$dist" && pwd)" ] || cp "$jar" "$dist/"
  found=$((found + 1))
done
[ "$found" -gt 0 ] || fail "No jar found in $libs."

[ -f "$dist/targets.json" ] && { echo "Kept the build's own $dist/targets.json ($found jar(s))."; exit 0; }

[ "$found" -eq 1 ] || fail "$found jars found but no $dist/targets.json. Let the build write it."
minecraft=$(prop minecraft_version); loader=$(prop mod_loader)
[ -n "$minecraft" ] || fail "minecraft_version is missing in $props."
case "$loader" in fabric|forge|neoforge|quilt) ;; *) fail "mod_loader in $props must be fabric, forge, neoforge or quilt, found '$loader'." ;; esac

jar_name=$(basename "$(ls "$dist"/*.jar | head -n1)")
printf '{"jars":[{"file":"%s","minecraft":%s,"loaders":["%s"],"required":%s,"optional":%s}]}\n' \
  "$jar_name" "$(json_list "$minecraft")" "$loader" \
  "$(json_list "$(prop required_dependencies)")" "$(json_list "$(prop optional_dependencies)")" > "$dist/targets.json"
echo "Wrote $dist/targets.json for $jar_name."
