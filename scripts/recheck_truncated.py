#!/usr/bin/env python3
"""Amendment v3 §5: REST full recheck for primary-window PRs whose GraphQL
contexts were truncated (>100). Labels per contract v1 latest-run rule.
Output: ../data/contexts_rest_full.jsonl
"""
import json, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_equivalence import rest_label

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"

def main():
    prs = []
    for fn in ("prs_graphql.jsonl", "prs_graphql_ext.jsonl"):
        pth = DATA / fn
        if pth.exists():
            prs += [json.loads(l) for l in pth.read_text().splitlines() if l.strip()]
    targets = [p for p in prs if p.get("contexts_truncated") and "2026-04-01" <= p["created_at"][:10] <= "2026-11-30"]
    print(f"truncated in primary window: {len(targets)}", flush=True)
    out_path = DATA / "contexts_rest_full.jsonl"
    done = set()
    if out_path.exists():
        for l in out_path.read_text().splitlines():
            if l.strip():
                done.add(json.loads(l)["key"])
    targets = [p for p in targets if p["key"] not in done]
    print(f"to fetch: {len(targets)}", flush=True)
    with open(out_path, "a") as f:
        def one(p):
            obs, failed, n = rest_label(p)
            # fail names: recompute names via REST runs for figure use
            return {"key": p["key"], "ci_observed": obs, "ci_failed": failed,
                    "n_check_names": n, "fail_check_names": [], "source": "rest_full_recheck"}
        with ThreadPoolExecutor(max_workers=4) as ex:
            futs = {ex.submit(one, p): p for p in targets}
            for fut in as_completed(futs):
                p = futs[fut]
                try:
                    rec = fut.result()
                except Exception as e:
                    print(p["key"], "retry sequential:", e, flush=True)
                    rec = one(p)
                f.write(json.dumps(rec) + "\n"); f.flush()
                print(rec["key"], rec["ci_failed"], flush=True)
    print("done")

if __name__ == "__main__":
    main()
