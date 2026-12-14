#!/usr/bin/env bash
# Live-safe demo of secret push protection.
# Pushes a FAKE, randomly generated storage-key-shaped value from a throwaway clone.
# GitHub push protection rejects the push, so nothing reaches the repository.
set -e
REPO="${1:-chrishm0036/contoso-autopistas-ops}"
rm -rf /tmp/pp-demo && gh repo clone "$REPO" /tmp/pp-demo -- -q && cd /tmp/pp-demo
git checkout -qb demo/secret-test && mkdir -p config
python3 -c "import base64,os;print('AZURE_STORAGE_CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=contosodemofake;AccountKey=%s;EndpointSuffix=core.windows.net'%base64.b64encode(os.urandom(64)).decode())" > config/demo.env
git add -A && git commit -qm "Add storage config" && git push -u origin demo/secret-test
