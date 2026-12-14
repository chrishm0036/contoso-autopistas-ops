#!/usr/bin/env bash
# Pre-session check: prints PASS/FAIL per item. Run it ~1 hour before the session and again 10 minutes before.
# Needs: gh, az (logged in to the subscription that holds the demo app), curl.
# Azure names are not stored in the repo: export DEMO_RG, DEMO_APP_PLAN (and optionally DEMO_APP) before running.
REPO="${1:-chrishm0036/contoso-autopistas-ops}"
RG="${DEMO_RG:?set DEMO_RG}"; PLAN="${DEMO_APP_PLAN:?set DEMO_APP_PLAN}"
APP="${DEMO_APP:-contoso-autopistas-ops-5829}"; URL="https://$APP.azurewebsites.net"
export GH_TOKEN="${GH_TOKEN:-$(gh auth token --user chrishm0036 2>/dev/null)}"
fail=0
check() { if [ "$2" = "ok" ]; then echo "PASS  $1"; else echo "FAIL  $1  -> $3"; fail=1; fi; }

body=$(curl -s -m 15 "$URL/health" || true)
echo "$body" | grep -q '"status":"ok"' && h=ok || h=bad
check "/health answers (DNS/GSA reachable)" "$h" "got: ${body:0:80}"
main=$(gh api "repos/$REPO/git/ref/heads/main" --jq '.object.sha[0:7]' 2>/dev/null)
echo "$body" | grep -q "\"sha\":\"$main\"" && s=ok || s=bad
check "live commit equals main ($main)" "$s" "site shows: $body"
bt=$(gh api "repos/$REPO/git/commits/$(gh api repos/$REPO/git/ref/tags/demo-baseline --jq .object.sha)" --jq .tree.sha)
mt=$(gh api "repos/$REPO/git/commits/$(gh api repos/$REPO/git/ref/heads/main --jq .object.sha)" --jq .tree.sha)
[ "$bt" = "$mt" ] && r=ok || r=bad
check "main is at the plain baseline" "$r" "run scripts/reset-demo.sh"
c=$(gh run list -R "$REPO" --branch main --workflow CI -L 1 --json conclusion --jq '.[0].conclusion')
[ "$c" = "success" ] && r=ok || r=bad
check "last CI run on main is green" "$r" "conclusion=$c"
d=$(gh run list -R "$REPO" --branch main --workflow Deploy -L 1 --json conclusion --jq '.[0].conclusion')
[ "$d" = "success" ] && r=ok || r=bad
check "last Deploy run on main is green" "$r" "conclusion=$d"
n=$(gh pr list -R "$REPO" --label keep-open --state open --json number --jq 'length')
[ "$n" -ge 1 ] && r=ok || r=bad
check "cloud-agent PR (label keep-open) is open" "$r" "none found"
oi=$(gh issue list -R "$REPO" --state open --label demo-change --json number --jq 'length')
[ "$oi" -ge 2 ] && r=ok || r=bad
check "demo issues are open" "$r" "open demo issues: $oi"
scm=$(az resource show -g $RG --namespace Microsoft.Web --resource-type basicPublishingCredentialsPolicies --parent sites/$APP -n scm --query properties.allow -o tsv 2>/dev/null)
[ "$scm" = "true" ] && r=ok || r=bad
check "SCM basic auth on (needed for deploy; a governance bot can switch it off)" "$r" "az resource update ... -n scm --set properties.allow=true"
ao=$(az webapp config show -g $RG -n $APP --query alwaysOn -o tsv 2>/dev/null)
[ "$ao" = "true" ] && r=ok || r=bad
check "Always On" "$r" "az webapp config set -g $RG -n $APP --always-on true"
sku=$(az appservice plan show -g $RG -n "$PLAN" --query sku.name -o tsv 2>/dev/null)
[ "$sku" = "B1" ] && r=ok || r=bad
check "plan is B1" "$r" "sku=$sku"
gh auth status 2>&1 | grep -q "chrishm0036" && r=ok || r=bad
check "gh knows chrishm0036" "$r" "gh auth login"
echo; [ $fail -eq 0 ] && echo "ALL GOOD" || echo "FIX THE FAILED ITEMS"
exit $fail
