#!/usr/bin/env python3
"""Value ledger: real GitHub timestamps for one pull request, durations computed in code.

Usage: scripts/value_ledger.py PR_NUMBER [OWNER/REPO]
Needs the `gh` CLI. Account: GH_TOKEN if set, otherwise the chrishm0036 token.
Nothing here is estimated: every cell is an API timestamp or a difference between two of them.
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime

REPO_DEFAULT = "chrishm0036/contoso-autopistas-ops"


def gh(*args):
    out = subprocess.run(["gh", *args], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return json.loads(out.stdout) if out.stdout.strip() else None


def ts(value):
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ") if value else None


def fmt(delta):
    secs = int(delta.total_seconds())
    return f"{secs // 60}m {secs % 60:02d}s"


def main():
    pr_no = sys.argv[1]
    repo = sys.argv[2] if len(sys.argv) > 2 else REPO_DEFAULT
    if "GH_TOKEN" not in os.environ:
        os.environ["GH_TOKEN"] = subprocess.run(
            ["gh", "auth", "token", "--user", "chrishm0036"], capture_output=True, text=True
        ).stdout.strip()

    pr = gh("api", f"repos/{repo}/pulls/{pr_no}")
    commits = gh("api", f"repos/{repo}/pulls/{pr_no}/commits", "--paginate")
    reviews = gh("api", f"repos/{repo}/pulls/{pr_no}/reviews", "--paginate") or []
    comments = gh("api", f"repos/{repo}/pulls/{pr_no}/comments", "--paginate") or []
    head = pr["head"]["sha"]
    checks = gh("api", f"repos/{repo}/commits/{head}/check-runs", "--paginate")["check_runs"]

    owner, name = repo.split("/")
    q = ("query{repository(owner:\"%s\",name:\"%s\"){pullRequest(number:%s){"
         "closingIssuesReferences(first:5){nodes{number createdAt}}}}}") % (owner, name, pr_no)
    nodes = gh("api", "graphql", "-f", f"query={q}")["data"]["repository"]["pullRequest"][
        "closingIssuesReferences"]["nodes"]
    issue_created = ts(nodes[0]["createdAt"][:19] + "Z") if nodes else None
    if not issue_created:
        # Fall back to "Closes #N" written in Spanish or English in the PR description.
        m = re.search(r"(?:closes|fixes|resolves|cierra|resuelve)\s+#(\d+)", pr.get("body") or "", re.I)
        if m:
            issue = gh("api", f"repos/{repo}/issues/{m.group(1)}")
            issue_created = ts(issue["created_at"])

    copilot_times = [
        ts(r["submitted_at"]) for r in reviews
        if "copilot" in (r["user"]["login"] or "").lower() and r.get("submitted_at")
    ] + [
        ts(c["created_at"]) for c in comments if "copilot" in (c["user"]["login"] or "").lower()
    ]
    # The Copilot review check re-runs on every push and is not a merge gate, so it is not counted here.
    gates = [c for c in checks if "copilot" not in c["name"].lower()]
    done = [ts(c["completed_at"]) for c in gates if c.get("completed_at")]
    all_green = bool(gates) and all(c["conclusion"] in ("success", "skipped", "neutral") for c in gates)

    deploy_done = health_live = None
    if pr.get("merge_commit_sha"):
        runs = gh("api", f"repos/{repo}/actions/workflows/deploy.yml/runs?head_sha={pr['merge_commit_sha']}")
        for run in runs["workflow_runs"]:
            jobs = gh("api", f"repos/{repo}/actions/runs/{run['id']}/jobs")["jobs"]
            for job in jobs:
                if job["conclusion"] != "success":
                    continue
                for step in job["steps"]:
                    if step["conclusion"] != "success":
                        continue
                    if "webapps-deploy" in step["name"]:
                        deploy_done = ts(step["completed_at"])
                    if step["name"].startswith("Smoke test"):
                        health_live = ts(step["completed_at"])

    events = [
        ("Issue created", issue_created),
        ("First commit", min(ts(c["commit"]["committer"]["date"]) for c in commits)),
        ("PR opened", ts(pr["created_at"])),
        ("First Copilot review comment", min(copilot_times) if copilot_times else None),
        ("Checks completed" + ("" if all_green else " (NOT all green)"), max(done) if done else None),
        ("Merged", ts(pr["merged_at"])),
        ("Deploy finished", deploy_done),
        ("/health shows new commit", health_live),
    ]

    print(f"### Value ledger - {repo} PR #{pr_no}\n")
    print("| Step | Timestamp (UTC) | Since previous step | Typical manual equivalent |")
    print("|---|---|---|---|")
    prev = None
    # Chronological order, so "since previous step" is never negative (e.g. a late Copilot review).
    for label, when in sorted((e for e in events if e[1]), key=lambda e: e[1]):
        delta = fmt(when - prev) if prev else "-"
        print(f"| {label} | {when.isoformat()}Z | {delta} | |")
        prev = when
    for label, when in events:
        if when is None:
            print(f"| {label} | not available | - | |")
    start = issue_created or events[1][1]
    end = health_live or deploy_done or ts(pr["merged_at"])
    if end:
        origin = "issue created" if issue_created else "first commit (no linked issue)"
        print(f"\n**Request to live ({origin} to last measured step): {fmt(end - start)}**")
    print("\nAI-credit consumption for this PR: not available from this account "
          "(Copilot usage reports need organisation or enterprise billing access).")


if __name__ == "__main__":
    main()
