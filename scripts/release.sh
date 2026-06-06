#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "Usage: $0 <version>"
  echo "Example: $0 v1.0.0"
  exit 1
fi

version="$1"

echo "Creating git tag $version"
git tag -a "$version" -m "Release $version"
git push origin "$version"

if command -v gh >/dev/null 2>&1; then
  echo "Creating GitHub release via gh CLI"
  gh release create "$version" --title "$version" --notes "Release $version"
else
  echo "gh CLI not found; created git tag only. Install GitHub CLI and run this script again to create a GH release."
fi
