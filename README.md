# Contoso Autopistas – Centro de Operaciones

Demo application for a GitHub Copilot + DevSecOps walkthrough. **All data is fictional.**

A small dashboard of toll plazas and incidents (Spanish UI): FastAPI backend, plain HTML/JS frontend, embedded JSON data (no database).

## Run locally

```bash
python3.12 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
pytest -v --cov=app --cov-fail-under=80
```

## Endpoints

`/` dashboard · `/health` status + version + commit SHA · `/api/resumen` · `/api/plazas` · `/api/incidencias` · `/api/incidencias.csv` (download)

## Delivery pipeline (what the demo shows)

| Control | Where |
|---|---|
| Pull request required, no force-push, required checks | `rulesets/main-protection.json` (apply with `scripts/apply-rulesets.sh`) |
| Tests + 80 % coverage gate | `.github/workflows/ci.yml` |
| Code scanning | `.github/workflows/codeql.yml` |
| Vulnerable dependency blocking | `.github/workflows/dependency-review.yml` |
| Secret scanning + push protection | repo settings; try `demo-secret-push.sh` |
| Deploy through a `production` environment, then smoke test on the new commit SHA | `.github/workflows/deploy.yml` |
| Copilot custom instructions | `.github/copilot-instructions.md`, `AGENTS.md` |

## Demo helpers

- `scripts/reset-demo.sh` – returns `main` to the tagged plain baseline (through a PR) and redeploys.
- `scripts/value-ledger.sh <PR number>` – prints real timestamps and durations from the GitHub API.
