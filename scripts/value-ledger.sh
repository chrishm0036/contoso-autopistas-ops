#!/usr/bin/env bash
# Thin wrapper: scripts/value-ledger.sh PR_NUMBER [OWNER/REPO]
exec python3 "$(dirname "$0")/value_ledger.py" "$@"
