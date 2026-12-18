#!/usr/bin/env python3
"""ASE C1 extension collection (amendment v3, 2026-07-01..2026-11-30): GitHub GraphQL search + statusCheckRollup.

Amendment rationale: REST per-PR collection needs ~6,900 calls at ~20-48s each
on this network (infeasible); GraphQL batches 100 PRs incl. CI rollup per call
(~30 calls total). Measurement equivalence vs REST check-runs definition is
validated on a 20-PR sample by validate_equivalence.py BEFORE main analysis.
See EXPERIMENT_CONTRACT_V2_AMENDMENT.md. Frozen frame/window/hypotheses unchanged.
Output: ../data/prs_graphql_ext.jsonl (one row per PR with rollup contexts).
Token: read from `gh auth token` at runtime; never written to disk.
"""
import json, subprocess, time, urllib.request, urllib.error
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
DATA.mkdir(parents=True, exist_ok=True)
REPOS = [
    ("webpack/webpack", "npm", "dev"), ("microsoft/vscode", "npm", "holdout"),
    ("microsoft/TypeScript", "npm", "dev"), ("eslint/eslint", "npm", "holdout"),
    ("pytest-dev/pytest", "pip", "dev"), ("psf/requests", "pip", "holdout"),
    ("pallets/flask", "pip", "dev"), ("pallets/click", "pip", "holdout"),
    ("apache/commons-io", "maven", "dev"), ("apache/commons-lang", "maven", "holdout"),
    ("google/guava", "maven", "dev"), ("actions/setup-python", "github-actions", "holdout"),
    ("actions/setup-node", "github-actions", "dev"), ("actions/checkout", "github-actions", "holdout"),
    ("actions/cache", "github-actions", "dev"),
]
QUERY = """
query($q:String!, $after:String){
  rateLimit{ cost remaining resetAt }
  search(query:$q, type:ISSUE, first:100, after:$after){
    issueCount pageInfo{ hasNextPage endCursor }
    nodes{ ... on PullRequest {
      number title state isDraft createdAt updatedAt closedAt mergedAt url
      headRefOid baseRefName additions deletions changedFiles
      author{ login } labels(first:20){ nodes{ name } }
      commits(last:1){ nodes{ commit{ oid statusCheckRollup{ state
        contexts(first:100){ totalCount nodes{
          __typename
          ... on CheckRun { name status conclusion }
          ... on StatusContext { context state }
        } } } } } }
    } }
  }
}
"""

def token():
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=30).stdout.strip()

TOK = token()
CALLS = 0

def gql(variables, retries=6):
    global CALLS
    body = json.dumps({"query": QUERY, "variables": variables}).encode()
    for attempt in range(retries):
        CALLS += 1
        req = urllib.request.Request("https://api.github.com/graphql", data=body, method="POST",
            headers={"Authorization": f"Bearer {TOK}", "Content-Type": "application/json",
                     "User-Agent": "ase-c1-collect/2.0"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                d = json.load(r)
            if "errors" in d:
                raise RuntimeError(str(d["errors"])[:400])
            return d["data"]
        except Exception as e:
            print(f"  gql retry {attempt+1}: {e}", flush=True)
            time.sleep(min(120, 15 * (attempt + 1)))
    raise RuntimeError("graphql failed after retries")

def main():
    out_path = DATA / "prs_graphql_ext.jsonl"
    done = {}
    if out_path.exists():
        for l in out_path.read_text().splitlines():
            if l.strip():
                o = json.loads(l); done[o["key"]] = o
    log = {"started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "repos": {}}
    with open(out_path, "a") as f:
        for repo, eco, split in REPOS:
            q = f"repo:{repo} type:pr author:dependabot[bot] created:2026-07-01..2026-11-30"
            after, total, n_new = None, None, 0
            while True:
                d = gql({"q": q, "after": after})
                s = d["search"]; total = s["issueCount"]
                for nd in s["nodes"]:
                    if not nd:
                        continue
                    key = f"{repo}#{nd['number']}"
                    if key in done:
                        continue
                    roll = None; contexts = []; ctx_total = 0
                    try:
                        roll = nd["commits"]["nodes"][0]["commit"]["statusCheckRollup"]
                    except Exception:
                        roll = None
                    if roll:
                        ctx_total = roll["contexts"]["totalCount"]
                        contexts = roll["contexts"]["nodes"]
                    rec = {"key": key, "repo": repo, "ecosystem": eco, "split": split,
                           "number": nd["number"], "title": nd["title"], "state": nd["state"],
                           "draft": nd["isDraft"], "created_at": nd["createdAt"], "updated_at": nd["updatedAt"],
                           "closed_at": nd["closedAt"], "merged_at": nd["mergedAt"], "merged": bool(nd["mergedAt"]),
                           "head_sha": nd["headRefOid"], "base_ref": nd["baseRefName"],
                           "changed_files": nd["changedFiles"], "additions": nd["additions"], "deletions": nd["deletions"],
                           "labels": [l["name"] for l in nd["labels"]["nodes"]],
                           "user": (nd.get("author") or {}).get("login"), "html_url": nd["url"],
                           "rollup_state": (roll or {}).get("state"), "contexts_total": ctx_total,
                           "contexts": contexts, "contexts_truncated": ctx_total > len(contexts)}
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush()
                    done[key] = rec; n_new += 1
                print(f"{repo}: page done, issueCount={total}, collected_new={n_new}, calls={CALLS}, gql_remaining={d['rateLimit']['remaining']}", flush=True)
                if not s["pageInfo"]["hasNextPage"]:
                    break
                after = s["pageInfo"]["endCursor"]
            log["repos"][repo] = {"issue_count": total, "new": n_new}
    log["calls"] = CALLS
    log["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    (DATA / "collect_graphql_ext_log.json").write_text(json.dumps(log, indent=1))
    print(json.dumps(log, indent=1))

if __name__ == "__main__":
    main()
