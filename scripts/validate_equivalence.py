#!/usr/bin/env python3
"""Amendment v2 equivalence check: GraphQL rollup label vs REST check-runs label.

Sample: seed 20261218, 20 CI-observed PRs from prs_graphql.jsonl.
REST label per contract v1: latest completed run per check name; fail if any
conclusion in {failure,timed_out,action_required,startup_failure} or any
status context failure / combined state failure.
Pass: >=19/20 agreement. Output: ../data/equivalence_check.json
"""
import json, random, subprocess, time, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import ci_outcome_gql, FAIL_CONCLUSIONS

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
TOK = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=30).stdout.strip()

def rest_get(path):
    for attempt in range(12):
        req = urllib.request.Request(f"https://api.github.com/{path}",
            headers={"Authorization": f"Bearer {TOK}", "Accept": "application/vnd.github+json",
                     "User-Agent": "ase-c1-equiv/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception as e:
            print(f"  rest retry {attempt+1} {path}: {e}", flush=True); time.sleep(min(90, 12 * (attempt + 1)))
    raise RuntimeError(path)

def rest_label(rec):
    repo, sha = rec["repo"], rec["head_sha"]
    runs, page = [], 1
    while True:
        d = rest_get(f"repos/{repo}/commits/{sha}/check-runs?per_page=100&page={page}")
        runs += d.get("check_runs", [])
        if len(runs) >= d.get("total_count", 0):
            break
        page += 1
    st = rest_get(f"repos/{repo}/commits/{sha}/status")
    latest = {}
    for r in runs:
        if r.get("status") != "completed":
            continue
        k = (r.get("completed_at") or "", r.get("id") or 0)
        if r["name"] not in latest or k > latest[r["name"]][0]:
            latest[r["name"]] = (k, r)
    lr = [v[1] for v in latest.values()]
    statuses = st.get("statuses", [])
    if not lr and not statuses:
        return (False, None, 0)
    failed = any((r.get("conclusion") or "") in FAIL_CONCLUSIONS for r in lr) \
        or any(s.get("state") == "failure" for s in statuses) or st.get("state") == "failure"
    return (True, bool(failed), len(lr))

def main():
    prs = []
    for fn in ("prs_graphql.jsonl", "prs_graphql_ext.jsonl"):
        pth = DATA / fn
        if pth.exists():
            prs += [json.loads(l) for l in pth.read_text().splitlines() if l.strip()]
    # amendment v3: sample from primary window 2026-04-01..2026-11-30
    primary = [p for p in prs if "2026-04-01" <= p["created_at"][:10] <= "2026-11-30"]
    observed = [p for p in primary if ci_outcome_gql(p)[0]]
    rng = random.Random(20261218)
    sample = rng.sample(observed, min(20, len(observed)))
    print(f"sample {len(sample)} of {len(observed)} CI-observed in primary window (n_primary={len(primary)})", flush=True)
    results = []
    def one(p):
        g_obs, g_fail, g_n, _ = ci_outcome_gql(p)
        r_obs, r_fail, r_n = rest_label(p)
        return {"key": p["key"], "gql_failed": g_fail, "rest_failed": r_fail,
                "gql_n": g_n, "rest_n": r_n, "agree": (g_fail == r_fail), "html_url": p["html_url"]}
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(one, p): p for p in sample}
        for fut in as_completed(futs):
            p = futs[fut]
            try:
                rec = fut.result()
            except Exception as e:
                print(p["key"], "FETCH FAILED, sequential retry:", e, flush=True)
                rec = one(p)
            results.append(rec)
            print(rec["key"], "GQL", rec["gql_failed"], "REST", rec["rest_failed"], "AGREE" if rec["agree"] else "DISAGREE", flush=True)
    results.sort(key=lambda x: x["key"])
    n_agree = sum(1 for r in results if r["agree"])
    out = {"n_sample": len(results), "n_agree": n_agree,
           "pass": n_agree >= 19 if len(results) == 20 else n_agree == len(results),
           "pass_rule": ">=19/20 agreement (amendment v2)", "results": results}
    (DATA / "equivalence_check.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("n_sample", "n_agree", "pass")}, indent=1))

if __name__ == "__main__":
    main()
