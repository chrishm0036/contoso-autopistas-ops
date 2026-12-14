#!/usr/bin/env bash
# Returns the demo to its plain baseline. Idempotent: running it twice changes nothing the second time.
#  1. closes open demo PRs (not Dependabot, not PRs labelled "keep-open" such as the pre-run cloud-agent PR)
#  2. reopens closed issues labelled "demo-change"
#  3. if main's file tree differs from the tag demo-baseline, opens a PR that restores that tree and merges
#     it (rebase merge) once the required checks pass. No force-push, so the ruleset stays untouched. Nothing is deleted.
#  4. makes sure the live site shows the current main commit (re-runs Deploy if not)
# Usage: scripts/reset-demo.sh [OWNER/REPO]
set -euo pipefail
REPO="${1:-chrishm0036/contoso-autopistas-ops}"
export GH_TOKEN="${GH_TOKEN:-$(gh auth token --user chrishm0036)}"
APP_URL="https://contoso-autopistas-ops-5829.azurewebsites.net"
log() { echo "[reset] $*"; }

log "1/4 closing open demo PRs"
closed=0
for row in $(gh pr list -R "$REPO" --state open --json number,author,labels \
    --jq '.[]|select(.author.login!="app/dependabot" and ([.labels[].name]|index("keep-open")|not))|.number'); do
  gh pr close "$row" -R "$REPO" -c "Closed by reset-demo.sh" >/dev/null && log "  closed PR #$row" && closed=$((closed+1))
done
[ "$closed" -eq 0 ] && log "  nothing to close"

log "2/4 reopening demo issues"
reopened=0
# REST list (not search) so an issue closed seconds ago is still found.
for n in $(gh api "repos/$REPO/issues?state=closed&labels=demo-change&per_page=50" --jq '.[]|select(.pull_request|not)|.number'); do
  gh issue reopen "$n" -R "$REPO" >/dev/null && log "  reopened issue #$n" && reopened=$((reopened+1))
done
[ "$reopened" -eq 0 ] && log "  nothing to reopen"

log "3/4 restoring main to tag demo-baseline"
base_sha=$(gh api "repos/$REPO/git/ref/tags/demo-baseline" --jq .object.sha)
base_tree=$(gh api "repos/$REPO/git/commits/$base_sha" --jq .tree.sha)
main_sha=$(gh api "repos/$REPO/git/ref/heads/main" --jq .object.sha)
main_tree=$(gh api "repos/$REPO/git/commits/$main_sha" --jq .tree.sha)
if [ "$base_tree" = "$main_tree" ]; then
  log "  main already matches the baseline tree"
else
  branch="reset/baseline-$(date -u +%Y%m%d-%H%M%S)"
  # Author with the GitHub noreply address so no personal email lands in public history.
  me=$(gh api user --jq .login); noreply="$(gh api user --jq .id)+$me@users.noreply.github.com"
  new=$(gh api "repos/$REPO/git/commits" -f message="Restore plain baseline for the demo" -f tree="$base_tree" \
        -f "parents[]=$main_sha" -f "author[name]=$me" -f "author[email]=$noreply" \
        -f "committer[name]=$me" -f "committer[email]=$noreply" --jq .sha)
  gh api "repos/$REPO/git/refs" -f ref="refs/heads/$branch" -f sha="$new" >/dev/null
  pr=$(gh pr create -R "$REPO" --base main --head "$branch" --title "Restore plain baseline for the demo" \
        --body "Restores the file tree of tag \`demo-baseline\` (created by scripts/reset-demo.sh)." | grep -o '[0-9]*$')
  log "  opened PR #$pr, waiting for required checks"
  for _ in $(seq 1 90); do
    sleep 10
    state=$(gh pr view "$pr" -R "$REPO" --json mergeStateStatus --jq .mergeStateStatus)
    [ "$state" = "CLEAN" ] && break
  done
  [ "$state" = "CLEAN" ] || { log "  checks did not go green in time (state=$state); PR #$pr left open"; exit 1; }
  # Rebase merge keeps the commit author (squash would use the account's primary email).
  if gh pr merge "$pr" -R "$REPO" --rebase >/dev/null; then log "  merged PR #$pr"; else log "  MERGE FAILED for PR #$pr"; exit 1; fi
fi

log "4/4 checking the live site"
main_sha=$(gh api "repos/$REPO/git/ref/heads/main" --jq .object.sha)
main_tree=$(gh api "repos/$REPO/git/commits/$main_sha" --jq .tree.sha)
[ "$main_tree" = "$base_tree" ] || { log "main does not match the baseline tree after the reset"; exit 1; }
short="${main_sha:0:7}"
live() { curl -s -m 15 "$APP_URL/health" | python3 -c "import sys,json;print(json.load(sys.stdin).get('sha',''))" 2>/dev/null || true; }
if [ "$(live)" != "$short" ]; then
  # Wait for a deploy already triggered by the merge; start one only if none is running.
  sleep 15
  active=$(gh run list -R "$REPO" --workflow deploy.yml --json status --jq '[.[]|select(.status!="completed")]|length')
  [ "$active" -eq 0 ] && [ "$(live)" != "$short" ] && { gh workflow run deploy.yml -R "$REPO" >/dev/null; log "  started Deploy"; }
  for _ in $(seq 1 60); do
    [ "$(live)" = "$short" ] && break
    sleep 10
  done
fi
[ "$(live)" = "$short" ] && log "live site shows main commit $short - reset complete" || { log "live site does not show $short yet"; exit 1; }
