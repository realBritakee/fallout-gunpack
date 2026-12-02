#!/usr/bin/env bash
# Reads a release tag and prints what the release workflows should do, as key=value lines
# (the workflows append them to $GITHUB_OUTPUT).
#   v1.2.3          publish=true   version_type=release
#   v1.2.3-beta.1   publish=true   version_type=beta
#   v1.2.3-alpha.1  publish=true   version_type=alpha
#   v1.2.3-test.1   publish=false  version_type=none   (build and check only)
# A project with one branch per Minecraft version adds +<minecraft version> (v1.2.3+1.21.1,
# v1.2.3-beta.1+1.21.1); it stays part of the version.
# Any other tag exits with an error before anything is uploaded.
set -euo pipefail

tag="${1:-}"
pattern='^v([0-9]+\.[0-9]+\.[0-9]+)(-(alpha|beta|test)\.([0-9]+))?(\+[0-9A-Za-z.]+)?$'

if [[ ! "$tag" =~ $pattern ]]; then
  echo "Tag '$tag' is not allowed. Use vX.Y.Z, vX.Y.Z-beta.N, vX.Y.Z-alpha.N or vX.Y.Z-test.N." >&2
  exit 1
fi

kind="${BASH_REMATCH[3]}"
case "$kind" in
  "")    publish=true;  version_type=release ;;
  beta)  publish=true;  version_type=beta ;;
  alpha) publish=true;  version_type=alpha ;;
  test)  publish=false; version_type=none ;;
esac

echo "version=${tag#v}"
echo "publish=$publish"
echo "version_type=$version_type"
