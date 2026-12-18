#!/usr/bin/env python3
"""ASE C1 data collection: Dependabot PRs + CI outcomes via GitHub REST API (gh CLI).

Frozen protocol: see ../EXPERIMENT_CONTRACT.md. Census within frozen repo frame
and window 2024-01-01..2026-06-30 (UTC, PR created_at). No sampling.
Outputs (../data/):
  prs_raw.jsonl        one JSON object per PR (search + pull detail merged)
  checks_raw.jsonl     one JSON object per PR head SHA (check-runs + status)
  collect_log.json     per-repo counts, API call counts, timestamps
Re-running resumes: PR numbers already in prs_raw.jsonl are skipped for detail
fetch; SHAs already in checks_raw.jsonl are skipped.
"""
import json, re, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
DATA.mkdir(parents=True, exist_ok=True)

# Frozen repo frame (EXPERIMENT_CONTRACT.md §3). ecosystem labels frozen too.
REPOS = [
    # (repo, ecosystem, split)  split frozen before outcome inspection.
    # Frame selected on search total_count volume probe only (2026-12-18);
    # no CI outcome was inspected per repo before freezing.
    ("webpack/webpack", "npm", "dev"),
    ("microsoft/vscode", "npm", "holdout"),
    ("microsoft/TypeScript", "npm", "dev"),
    ("eslint/eslint", "npm", "holdout"),
    ("pytest-dev/pytest", "pip", "dev"),
    ("psf/requests", "pip", "holdout"),
    ("pallets/flask", "pip", "dev"),
    ("pallets/click", "pip", "holdout"),
    ("apache/commons-io", "maven", "dev"),
    ("apache/commons-lang", "maven", "holdout"),
    ("google/guava", "maven", "dev"),
    ("actions/setup-python", "github-actions", "holdout"),
    ("actions/setup-node", "github-actions", "dev"),
    ("actions/checkout", "github-actions", "holdout"),
    ("actions/cache", "github-actions", "dev"),
]
WINDOW = ("2024-01-01", "2026-06-30")
QUARTERS = [
    ("2024-01-01", "2024-03-31"), ("2024-04-01", "2024-06-30"),
    ("2024-07-01", "2024-09-30"), ("2024-10-01", "2024-12-31"),
    ("2025-01-01", "2025-03-31"), ("2025-04-01", "2025-06-30"),
    ("2025-07-01", "2025-09-30"), ("2025-10-01", "2025-12-31"),
    ("2026-01-01", "2026-03-31"), ("2026-04-01", "2026-06-30"),
]
API_CALLS = 0

def gh(args, retries=12):
    global API_CALLS
    for attempt in range(retries):
        API_CALLS += 1
        p = subprocess.run(["gh", "api"] + args, capture_output=True, text=True, timeout=120)
        if p.returncode == 0:
            return json.loads(p.stdout) if p.stdout.strip() else None
        err = (p.stderr or p.stdout or "")[:300]
        if "rate limit" in err.lower() or "403" in err or "429" in err:
            wait = min(600, 90 * (attempt + 1))
            print(f"  rate-limit backoff {wait}s (attempt {attempt+1}): {err}", flush=True); time.sleep(wait); continue
        if attempt < retries - 1:
            time.sleep(5 * (attempt + 1)); continue
        raise RuntimeError(f"gh api {' '.join(args)} failed: {err}")
    raise RuntimeError("unreachable")

def search_pr_numbers(repo):
    nums = []
    for a, b in QUARTERS:
        q = f"repo:{repo} type:pr author:dependabot[bot] created:{a}..{b}"
        page = 1
        while True:
            d = gh(["-X", "GET", "search/issues", "-f", f"q={q}", "-f", "per_page=100", "-f", f"page={page}"])
            items = d.get("items", [])
            nums += [it["number"] for it in items]
            if len(items) < 100 or page * 100 >= min(d.get("total_count", 0), 1000):
                break
            page += 1
            time.sleep(2.2)  # search API polite spacing (30/min auth)
        time.sleep(2.2)
    return sorted(set(nums))

def load_jsonl(path, key):
    seen = {}
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                o = json.loads(line); seen[o[key]] = o
    return seen

LOCK = threading.Lock()

def fetch_one(repo, eco, split, n, done_prs, done_checks, pf, cf):
    key = f"{repo}#{n}"
    with LOCK:
        have_pr = key in done_prs
    if not have_pr:
        d = gh([f"repos/{repo}/pulls/{n}"])
        rec = {
            "key": key, "repo": repo, "ecosystem": eco, "split": split, "number": n,
            "title": d["title"], "state": d["state"], "draft": d.get("draft"),
            "created_at": d["created_at"], "updated_at": d["updated_at"],
            "closed_at": d.get("closed_at"), "merged_at": d.get("merged_at"),
            "merged": d.get("merged"), "head_sha": d["head"]["sha"],
            "base_ref": d["base"]["ref"], "changed_files": d.get("changed_files"),
            "additions": d.get("additions"), "deletions": d.get("deletions"),
            "commits": d.get("commits"), "labels": [l["name"] for l in d.get("labels", [])],
            "user": d["user"]["login"], "html_url": d["html_url"],
        }
        with LOCK:
            if key not in done_prs:
                pf.write(json.dumps(rec, ensure_ascii=False) + "\n"); pf.flush()
                done_prs[key] = rec
    with LOCK:
        sha = done_prs[key]["head_sha"]
        have_chk = f"{repo}@{sha}" in done_checks
    if have_chk:
        return (0, 0)
    cr = gh([f"repos/{repo}/commits/{sha}/check-runs", "-f", "per_page=100"])
    runs = cr.get("check_runs", [])
    total = cr.get("total_count", len(runs)); page = 2
    while len(runs) < total:
        cr2 = gh([f"repos/{repo}/commits/{sha}/check-runs", "-f", "per_page=100", "-f", f"page={page}"])
        runs += cr2.get("check_runs", []); page += 1
    st = gh([f"repos/{repo}/commits/{sha}/status"])
    crec = {"key": f"{repo}@{sha}", "repo": repo, "sha": sha, "pr_number": n,
            "check_runs": [{"name": r["name"], "status": r["status"], "conclusion": r.get("conclusion"),
                            "completed_at": r.get("completed_at"), "id": r["id"],
                            "app": (r.get("app") or {}).get("slug")} for r in runs],
            "status_state": st.get("state"), "status_total": st.get("total_count"),
            "statuses": [{"context": s["context"], "state": s["state"]} for s in st.get("statuses", [])]}
    with LOCK:
        if crec["key"] not in done_checks:
            cf.write(json.dumps(crec, ensure_ascii=False) + "\n"); cf.flush()
            done_checks[crec["key"]] = crec
            return (1, 1)
    return (1, 0)

def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    prs_path, checks_path = DATA / "prs_raw.jsonl", DATA / "checks_raw.jsonl"
    done_prs = load_jsonl(prs_path, "key")
    done_checks = load_jsonl(checks_path, "key")
    log = {"window": WINDOW, "repos": {}, "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "workers": 6}
    with open(prs_path, "a") as pf, open(checks_path, "a") as cf:
        for repo, eco, split in REPOS:
            if only and repo != only:
                continue
            print(f"== {repo} ({eco}/{split}) ==", flush=True)
            nums = search_pr_numbers(repo)
            print(f"  search PRs: {len(nums)}", flush=True)
            n_done = 0
            with ThreadPoolExecutor(max_workers=6) as ex:
                futs = {ex.submit(fetch_one, repo, eco, split, n, done_prs, done_checks, pf, cf): n for n in nums}
                for fut in as_completed(futs):
                    fut.result()  # propagate errors (resume-safe: rerun skips done)
                    n_done += 1
                    if n_done % 100 == 0:
                        print(f"  {repo}: {n_done}/{len(nums)} api_calls={API_CALLS}", flush=True)
            log["repos"][repo] = {"search_prs": len(nums), "completed": n_done}
            print(f"  done {n_done}/{len(nums)}, api_calls={API_CALLS}", flush=True)
    log["api_calls"] = API_CALLS
    log["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    (DATA / "collect_log.json").write_text(json.dumps(log, indent=1))
    print(json.dumps(log, indent=1))

if __name__ == "__main__":
    main()
