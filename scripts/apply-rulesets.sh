#!/usr/bin/env bash
# Rulesets as code: creates or updates every JSON file in rulesets/ on a repository.
# The same JSON, plus a "repository_property" condition, is what you apply at organisation level.
# Usage: scripts/apply-rulesets.sh OWNER/REPO
set -euo pipefail
REPO="${1:?usage: apply-rulesets.sh OWNER/REPO}"
cd "$(dirname "$0")/.."
for f in rulesets/*.json; do
  name=$(python3 -c "import json,sys;print(json.load(open('$f'))['name'])")
  id=$(gh api "repos/$REPO/rulesets" --jq ".[] | select(.name==\"$name\") | .id")
  if [ -n "$id" ]; then
    gh api -X PUT "repos/$REPO/rulesets/$id" --input "$f" >/dev/null && echo "updated $name"
  else
    gh api -X POST "repos/$REPO/rulesets" --input "$f" >/dev/null && echo "created $name"
  fi
done
