#!/usr/bin/env python3
"""ASE C1 analysis (stdlib only, offline-reproducible on ASUS).

Inputs: ../data/prs_graphql.jsonl (frozen by collect_graphql.py, amendment v2)
Outputs: ../data/frozen_prs.csv, ../data/results.json, ../data/tables/*.csv
Protocol: ../EXPERIMENT_CONTRACT.md + ../EXPERIMENT_CONTRACT_V2_AMENDMENT.md.
Seed 20261218 (audit sampling only).
"""
import csv, hashlib, json, math, random, re, statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
SEED = 20261218
FAIL_CONCLUSIONS = {"failure", "timed_out", "action_required", "startup_failure"}

BUMP_RE = re.compile(r"^Bump (.+?) from ([^\s]+) to ([^\s]+)", re.IGNORECASE)
GROUP_RE = re.compile(r"\bgroup\b.*\bupdates?\b|\bwith \d+ updates?\b", re.IGNORECASE)
PREFIX_RE = re.compile(r"^[a-z]+(\([^)]*\))?:\s*", re.IGNORECASE)  # amendment v5: conventional-commit prefix

def parse_version(v):
    v = v.strip().lstrip("vV").rstrip(".,;")
    v = v.split("+")[0]
    core = v.split("-")[0]
    parts = core.split(".")
    nums = []
    for p in parts[:3]:
        m = re.match(r"(\d+)", p)
        if not m:
            return None
        nums.append(int(m.group(1)))
    while len(nums) < 3:
        nums.append(0)
    return tuple(nums)

def classify_bump(title):
    if GROUP_RE.search(title) or " group" in title.lower():
        return {"bump_type": "grouped", "dep": None, "from_v": None, "to_v": None}
    t = title.strip()
    m_pre = PREFIX_RE.match(t)
    if m_pre and t[m_pre.end():].lower().startswith("bump"):
        t = t[m_pre.end():]
    m = BUMP_RE.match(t)
    if not m:
        return {"bump_type": "unparsed", "dep": None, "from_v": None, "to_v": None}
    dep, fv, tv = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
    a, b = parse_version(fv), parse_version(tv)
    if a is None or b is None:
        return {"bump_type": "unparsed", "dep": dep, "from_v": fv, "to_v": tv}
    if b[0] != a[0]:
        t = "major"
    elif b[1] != a[1]:
        t = "minor"
    elif b[2] != a[2]:
        t = "patch"
    else:
        t = "patch"  # prerelease-only change counts as patch (frozen rule)
    # 0.x-adjusted sensitivity: 0.x minor change treated as major-equivalent
    t_adj = t
    if a[0] == 0 and b[0] == 0 and b[1] != a[1]:
        t_adj = "major"
    return {"bump_type": t, "bump_type_0xadj": t_adj, "dep": dep, "from_v": fv, "to_v": tv}

FAIL_GQL = {"FAILURE", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE"}

def ci_outcome_gql(rec):
    """GraphQL rollup -> (observed, failed, n_contexts_completed, fail_names).
    Amendments v2+v4: failed iff rollup_state==FAILURE (platform aggregate over
    ALL contexts, resolves >100 truncation) OR any completed context in fail set.
    Equivalence vs REST validated separately (validate_equivalence.py)."""
    contexts = rec.get("contexts") or []
    completed = []
    for c in contexts:
        if c.get("__typename") == "CheckRun":
            if c.get("status") == "COMPLETED":
                completed.append(c)
        elif c.get("__typename") == "StatusContext":
            completed.append(c)
    if not completed:
        return (False, None, 0, [])
    fail_names = []
    for c in completed:
        if c.get("__typename") == "CheckRun" and (c.get("conclusion") or "") in FAIL_GQL:
            fail_names.append(c.get("name") or "?")
        elif c.get("__typename") == "StatusContext" and (c.get("state") or "") in ("FAILURE", "ERROR"):
            fail_names.append(c.get("context") or "?")
    failed = bool(fail_names) or rec.get("rollup_state") == "FAILURE"
    if failed and not fail_names:
        fail_names = ["(beyond-first-100-contexts-rollup-FAILURE)"]
    return (True, failed, len(completed), fail_names)

def wilson(k, n, z=1.959964):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))

def rr_ci(a, n1, c, n0):
    """Risk ratio (a/n1)/(c/n0), log-method 95% CI. Returns dict."""
    if n1 == 0 or n0 == 0:
        return {"rr": None, "lo": None, "hi": None, "p_fisher": None}
    # Haldane correction only if a zero cell
    aa, cc = a, c
    if a == 0 or c == 0:
        aa, cc = a + 0.5, c + 0.5
        n1e, n0e = n1 + 1, n0 + 1
    else:
        n1e, n0e = n1, n0
    rr = (aa / n1e) / (cc / n0e)
    se = math.sqrt(1 / aa - 1 / n1e + 1 / cc - 1 / n0e)
    lo = math.exp(math.log(rr) - 1.959964 * se)
    hi = math.exp(math.log(rr) + 1.959964 * se)
    return {"rr": rr, "lo": lo, "hi": hi, "p_fisher": fisher_exact(a, n1 - a, c, n0 - c)}

def fisher_exact(a, b, c, d):
    """Two-sided Fisher exact p via hypergeometric enumeration (stdlib)."""
    n = a + b + c + d
    r1, c1 = a + b, a + c
    def hyp(x):
        return math.exp(math.lgamma(r1 + 1) - math.lgamma(x + 1) - math.lgamma(r1 - x + 1)
                        + math.lgamma(n - r1 + 1) - math.lgamma(c1 - x + 1) - math.lgamma(n - r1 - c1 + x + 1)
                        - (math.lgamma(n + 1) - math.lgamma(c1 + 1) - math.lgamma(n - c1 + 1)))
    lo = max(0, c1 - (n - r1)); hi = min(r1, c1)
    p_obs = hyp(a)
    return min(1.0, sum(hyp(x) for x in range(lo, hi + 1) if hyp(x) <= p_obs * (1 + 1e-9)))

def cmh_rr(strata):
    """Cochran-Mantel-Haenszel common RR across strata [(a,n1,c,n0),...]."""
    num = den = 0.0
    for a, n1, c, n0 in strata:
        N = n1 + n0
        if N == 0:
            continue
        num += a * n0 / N
        den += c * n1 / N
    return (num / den) if den > 0 else None

def parse_dt(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None

PRIMARY_START, PRIMARY_END = "2026-04-01", "2026-11-30"  # amendment v3

def main():
    prs, seen = [], set()
    for fn in ("prs_graphql.jsonl", "prs_graphql_ext.jsonl"):
        pth = DATA / fn
        if pth.exists():
            for l in pth.read_text().splitlines():
                if l.strip():
                    o = json.loads(l)
                    if o["key"] not in seen:
                        seen.add(o["key"]); prs.append(o)
    # REST full-context overrides for truncated PRs in primary window (amendment v3 §5)
    rest_full = {}
    rf_path = DATA / "contexts_rest_full.jsonl"
    if rf_path.exists():
        for l in rf_path.read_text().splitlines():
            if l.strip():
                o = json.loads(l); rest_full[o["key"]] = o
    rows = []
    for p in prs:
        b = classify_bump(p["title"])
        obs, failed, nruns, fnames = ci_outcome_gql(p)
        label_source = "graphql_rollup"
        if p["key"] in rest_full:
            rf = rest_full[p["key"]]
            obs, failed, nruns, fnames = rf["ci_observed"], rf["ci_failed"], rf["n_check_names"], rf["fail_check_names"]
            label_source = "rest_full_recheck"
        created, merged, closed = parse_dt(p["created_at"]), parse_dt(p.get("merged_at")), parse_dt(p.get("closed_at"))
        rows.append({
            "key": p["key"], "repo": p["repo"], "ecosystem": p["ecosystem"], "split": p["split"],
            "number": p["number"], "title": p["title"], "dep": b.get("dep"), "from_v": b.get("from_v"),
            "to_v": b.get("to_v"), "bump_type": b["bump_type"], "bump_type_0xadj": b.get("bump_type_0xadj", b["bump_type"]),
            "created_at": p["created_at"], "state": p["state"], "merged": bool(p.get("merged_at")),
            "ci_observed": obs, "ci_failed": failed, "n_check_names": nruns,
            "in_primary_window": PRIMARY_START <= p["created_at"][:10] <= PRIMARY_END,
            "label_source": label_source,
            "rollup_state": p.get("rollup_state"), "contexts_total": p.get("contexts_total"),
            "contexts_truncated": p.get("contexts_truncated"),
            "fail_check_names": ";".join(fnames[:10]),
            "changed_files": p.get("changed_files"), "additions": p.get("additions"), "deletions": p.get("deletions"),
            "hours_to_merge": ((merged - created).total_seconds() / 3600) if merged else None,
            "hours_to_close": ((closed - created).total_seconds() / 3600) if closed else None,
            "html_url": p["html_url"],
        })
    rows.sort(key=lambda r: (r["repo"], r["number"]))
    # frozen CSV + hash
    fields = list(rows[0].keys())
    csv_path = DATA / "frozen_prs.csv"
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    sha = hashlib.sha256(csv_path.read_bytes()).hexdigest()

    single = [r for r in rows if r["bump_type"] in ("major", "minor", "patch")]
    single_primary = [r for r in single if r["in_primary_window"]]
    primary = [r for r in single_primary if r["ci_observed"]]
    primary_window_rows = [r for r in rows if r["in_primary_window"]]
    def strat(rs, key="bump_type"):
        out = {}
        for t in ("major", "minor", "patch", "grouped", "unparsed"):
            sub = [r for r in rs if r[key] == t]
            obs = [r for r in sub if r["ci_observed"]]
            k = sum(1 for r in obs if r["ci_failed"])
            lo, hi = wilson(k, len(obs))
            out[t] = {"n_prs": len(sub), "n_ci_observed": len(obs), "n_ci_failed": k,
                      "fail_rate": (k / len(obs)) if obs else None, "wilson95": [lo, hi],
                      "merged_rate": (sum(1 for r in sub if r["merged"]) / len(sub)) if sub else None,
                      "closed_unmerged_rate": (sum(1 for r in sub if r["state"] == "CLOSED" and not r["merged"]) / len(sub)) if sub else None,
                      "median_hours_to_merge": (statistics.median([r["hours_to_merge"] for r in sub if r["hours_to_merge"] is not None]) if any(r["hours_to_merge"] is not None for r in sub) else None)}
        return out
    def contrast(rs, t1="major", t0="patch", key="bump_type"):
        s1 = [r for r in rs if r[key] == t1 and r["ci_observed"]]
        s0 = [r for r in rs if r[key] == t0 and r["ci_observed"]]
        a = sum(1 for r in s1 if r["ci_failed"]); c = sum(1 for r in s0 if r["ci_failed"])
        d = rr_ci(a, len(s1), c, len(s0)); d.update({"a_fail": a, "n1": len(s1), "c_fail": c, "n0": len(s0)})
        return d
    def by_repo_strata(rs):
        st = []
        for repo in sorted(set(r["repo"] for r in rs)):
            sub = [r for r in rs if r["repo"] == repo]
            s1 = [r for r in sub if r["bump_type"] == "major" and r["ci_observed"]]
            s0 = [r for r in sub if r["bump_type"] == "patch" and r["ci_observed"]]
            st.append((sum(1 for r in s1 if r["ci_failed"]), len(s1), sum(1 for r in s0 if r["ci_failed"]), len(s0)))
        return st

    pooled = contrast(primary)
    holdout = contrast([r for r in primary if r["split"] == "holdout"])
    dev = contrast([r for r in primary if r["split"] == "dev"])
    minor_c = contrast(primary, "minor", "patch")
    adj = contrast(primary, "major", "patch", key="bump_type_0xadj")
    grouped_rows = [r for r in primary_window_rows if r["ci_observed"]]
    grp = contrast(grouped_rows, "grouped", "patch") if any(r["bump_type"] == "grouped" for r in grouped_rows) else None
    orig_window = contrast([r for r in primary if r["created_at"][:10] <= "2026-06-30"])
    # ecosystem contrasts
    eco = {}
    for e in sorted(set(r["ecosystem"] for r in primary)):
        eco[e] = contrast([r for r in primary if r["ecosystem"] == e])
    # per-repo table
    per_repo = {}
    for repo in sorted(set(r["repo"] for r in rows)):
        sub = [r for r in rows if r["repo"] == repo]
        subp = [r for r in sub if r["in_primary_window"]]
        per_repo[repo] = {"ecosystem": sub[0]["ecosystem"], "split": sub[0]["split"],
                          "n_prs_long": len(sub), "n_prs_primary": len(subp),
                          "by_bump_primary": strat(subp), "by_bump_long": strat(sub),
                          "major_vs_patch": contrast([r for r in subp if r["ci_observed"]])}
    # sensitivities (frozen in contract §5-6): exclude webpack, CI-unobserved bounds, yearly
    no_webpack = contrast([r for r in primary if r["repo"] != "webpack/webpack"])
    def bounds(t1="major", t0="patch"):
        s1 = [r for r in single_primary if r["bump_type"] == t1]; s0 = [r for r in single_primary if r["bump_type"] == t0]
        a = sum(1 for r in s1 if r["ci_failed"]); c = sum(1 for r in s0 if r["ci_failed"])
        u1 = sum(1 for r in s1 if not r["ci_observed"]); u0 = sum(1 for r in s0 if not r["ci_observed"])
        # worst case against H1: unobserved majors = success, unobserved patches = failure
        lo = rr_ci(a, len(s1), c + u0, len(s0))
        hi = rr_ci(a + u1, len(s1), c, len(s0))
        return {"rr_worst_for_h1": lo, "rr_best_for_h1": hi, "u_major": u1, "u_patch": u0}
    monthly = {}
    for m in ("2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11"):
        sub = [r for r in primary if r["created_at"].startswith(m)]
        monthly[m] = {"by_bump": strat([r for r in primary_window_rows if r["created_at"].startswith(m)]),
                      "major_vs_patch": contrast(sub)}
    yearly_long = {}
    for y in ("2024", "2025", "2026"):
        yearly_long[y] = {"by_bump_outcomes": strat([r for r in rows if r["created_at"].startswith(y)])}
    # achieved power: normal-approx detectable RR at 80% power given patch baseline
    def detectable_rr(n1, n0, p0):
        if not n1 or not n0 or p0 is None or p0 <= 0:
            return None
        za, zb = 1.959964, 0.841621
        lo_r, hi_r = 1.0, 20.0
        for _ in range(60):
            mid = (lo_r + hi_r) / 2
            p1 = min(0.999, p0 * mid)
            se = math.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
            z = (p1 - p0) / se if se > 0 else 0
            if z < za + zb:
                lo_r = mid
            else:
                hi_r = mid
        return (lo_r + hi_r) / 2
    patch_obs = [r for r in primary if r["bump_type"] == "patch"]
    p_patch = (sum(1 for r in patch_obs if r["ci_failed"]) / len(patch_obs)) if patch_obs else None
    det_rr = detectable_rr(pooled["n1"], pooled["n0"], p_patch)
    # gate (frozen): pooled RR>=1.8 AND lower95>1.2 AND holdout RR>=1.3
    gate = bool(pooled["rr"] and pooled["rr"] >= 1.8 and pooled["lo"] and pooled["lo"] > 1.2
                and holdout["rr"] and holdout["rr"] >= 1.3)
    inconclusive = bool(pooled["n1"] < 40 or pooled["n0"] < 80)
    # audit samples (seeded): 30 parse audit keys, 20 CI audit keys
    rng = random.Random(SEED)
    audit_parse = rng.sample(rows, min(30, len(rows)))
    audit_ci = rng.sample(primary, min(20, len(primary))) if primary else []
    results = {
        "frozen_csv": "data/frozen_prs.csv", "frozen_csv_sha256": sha,
        "primary_window": [PRIMARY_START, PRIMARY_END],
        "n_prs_total_long": len(rows), "n_prs_primary_window": len(primary_window_rows),
        "n_single_parseable_long": len(single), "n_single_primary": len(single_primary),
        "n_primary_ci_observed_single": len(primary),
        "n_grouped_primary": sum(1 for r in primary_window_rows if r["bump_type"] == "grouped"),
        "n_unparsed_primary": sum(1 for r in primary_window_rows if r["bump_type"] == "unparsed"),
        "n_grouped_long": sum(1 for r in rows if r["bump_type"] == "grouped"),
        "n_unparsed_long": sum(1 for r in rows if r["bump_type"] == "unparsed"),
        "ci_observed_share_single_primary": (len(primary) / len(single_primary)) if single_primary else None,
        "n_rest_rechecked": sum(1 for r in rows if r["label_source"] == "rest_full_recheck"),
        "by_bump_primary": strat(primary_window_rows), "by_bump_long": strat(rows),
        "major_vs_patch_pooled": pooled,
        "major_vs_patch_dev": dev, "major_vs_patch_holdout": holdout,
        "minor_vs_patch_pooled": minor_c, "major_vs_patch_0xadj": adj,
        "grouped_vs_patch": grp, "orig_window_apr_jun_major_vs_patch": orig_window,
        "cmh_rr_by_repo": cmh_rr(by_repo_strata(primary)),
        "by_ecosystem_major_vs_patch": eco, "per_repo": per_repo,
        "gate_supported": gate, "inconclusive_power": inconclusive,
        "verdict": ("INCONCLUSIVE" if inconclusive else ("SUPPORTED" if gate else "NOT_SUPPORTED")),
        "exclude_webpack_major_vs_patch": no_webpack, "ci_unobserved_bounds": bounds(),
        "monthly_primary": monthly, "yearly_long_outcomes": yearly_long,
        "patch_baseline_fail_rate": p_patch, "detectable_rr_80pct": det_rr,
        "gate_rule": "SUPPORTED iff pooled RR>=1.8 AND pooled lower95>1.2 AND holdout RR>=1.3; INCONCLUSIVE iff major n<40 or patch n<80 (primary CI-observed)",
        "audit_parse_keys": [r["key"] for r in audit_parse],
        "audit_ci_keys": [r["key"] for r in audit_ci],
        "seed": SEED,
    }
    (DATA / "results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False))
    tdir = DATA / "tables"; tdir.mkdir(exist_ok=True)
    with open(tdir / "by_bump_primary.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["bump_type", "n_prs", "n_ci_observed", "n_ci_failed", "fail_rate", "wilson_lo", "wilson_hi", "merged_rate", "closed_unmerged_rate", "median_hours_to_merge"])
        for t, d in results["by_bump_primary"].items():
            w.writerow([t, d["n_prs"], d["n_ci_observed"], d["n_ci_failed"], d["fail_rate"], d["wilson95"][0], d["wilson95"][1], d["merged_rate"], d["closed_unmerged_rate"], d["median_hours_to_merge"]])
    with open(tdir / "by_bump_long.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["bump_type", "n_prs", "n_ci_observed", "n_ci_failed", "fail_rate", "wilson_lo", "wilson_hi", "merged_rate", "closed_unmerged_rate", "median_hours_to_merge"])
        for t, d in results["by_bump_long"].items():
            w.writerow([t, d["n_prs"], d["n_ci_observed"], d["n_ci_failed"], d["fail_rate"], d["wilson95"][0], d["wilson95"][1], d["merged_rate"], d["closed_unmerged_rate"], d["median_hours_to_merge"]])
    with open(tdir / "per_repo.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["repo", "ecosystem", "split", "n_prs_long", "n_prs_primary", "major_n", "major_fail", "patch_n", "patch_fail", "rr", "rr_lo", "rr_hi"])
        for repo, d in per_repo.items():
            c = d["major_vs_patch"]
            w.writerow([repo, d["ecosystem"], d["split"], d["n_prs_long"], d["n_prs_primary"], c["n1"], c["a_fail"], c["n0"], c["c_fail"], c["rr"], c["lo"], c["hi"]])
    print(json.dumps({k: results[k] for k in ("n_prs_total_long", "n_prs_primary_window", "n_primary_ci_observed_single", "major_vs_patch_pooled", "major_vs_patch_holdout", "verdict", "frozen_csv_sha256")}, indent=1))

if __name__ == "__main__":
    main()
