#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "Usage: $0 <tag>  (e.g. v1.0.0)"
  exit 1
fi

TAG="$1"

git tag "$TAG"
git push origin "$TAG"

echo "Tag pushed: $TAG"
echo "GitHub Actions will build and create a release automatically."
