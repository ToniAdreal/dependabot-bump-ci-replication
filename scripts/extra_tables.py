#!/usr/bin/env python3
"""ASE C1 supplementary tables from frozen_prs.csv (stdlib only).
Outputs: ../data/tables/ci_by_outcome.csv, fail_check_names.csv,
dev_holdout_by_bump.csv, monthly_counts.csv
"""
import csv
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"

def main():
    rows = list(csv.DictReader(open(DATA / "frozen_prs.csv")))
    prim = [r for r in rows if r["in_primary_window"] == "True"]
    tdir = DATA / "tables"; tdir.mkdir(exist_ok=True)
    # CI x outcome (primary window, CI-observed)
    with open(tdir / "ci_by_outcome.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["ci_failed", "merged", "closed_unmerged", "open", "total"])
        for failed in ("True", "False"):
            sub = [r for r in prim if r["ci_failed"] == failed]
            w.writerow([failed, sum(1 for r in sub if r["merged"] == "True"),
                        sum(1 for r in sub if r["state"] == "CLOSED" and r["merged"] != "True"),
                        sum(1 for r in sub if r["state"] == "OPEN"), len(sub)])
    # fail check names top 20 (primary window)
    cnt = Counter()
    for r in prim:
        if r["ci_failed"] == "True":
            for name in filter(None, r["fail_check_names"].split(";")):
                cnt[name] += 1
    with open(tdir / "fail_check_names.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["check_name", "n_prs_with_this_failure"])
        for name, n in cnt.most_common(20):
            w.writerow([name, n])
    # dev/holdout by bump (primary window)
    with open(tdir / "dev_holdout_by_bump.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["split", "bump_type", "n", "n_failed", "fail_rate"])
        for split in ("dev", "holdout"):
            for t in ("major", "minor", "patch", "grouped", "unparsed"):
                sub = [r for r in prim if r["split"] == split and r["bump_type"] == t]
                k = sum(1 for r in sub if r["ci_failed"] == "True")
                w.writerow([split, t, len(sub), k, (k / len(sub)) if sub else ""])
    # monthly counts (primary window)
    with open(tdir / "monthly_counts.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["month", "major_n", "major_fail", "minor_n", "minor_fail", "patch_n", "patch_fail", "grouped_n", "grouped_fail"])
        for m in ("2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11"):
            vals = [m]
            for t in ("major", "minor", "patch", "grouped"):
                sub = [r for r in prim if r["created_at"].startswith(m) and r["bump_type"] == t]
                vals += [len(sub), sum(1 for r in sub if r["ci_failed"] == "True")]
            w.writerow(vals)
    print("extra tables written")

if __name__ == "__main__":
    main()
