#!/usr/bin/env python3
"""Render 16 figures for the ASE-line Dependabot bump-type / CI-failure paper.

Layout follows figure_refs_high/ref01..ref16.png (ChatGPT High image-generator
reference batch). All plotted numbers come from frozen data files only:
data/frozen_prs.csv, data/results.json, data/tables/*.csv, data/prs_graphql*.jsonl.
No number is taken from any reference image.
"""
import csv, hashlib, json, math, os
from collections import Counter, defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "figures")
os.makedirs(OUT, exist_ok=True)

NAVY, GREYBLUE, BRICK, OLIVE, WARMGREY = "#1F4E79", "#7F9DBD", "#B34A3C", "#6A7F4F", "#8A8378"
BUMP_COLORS = {"major": NAVY, "minor": GREYBLUE, "patch": BRICK, "grouped": OLIVE, "unparsed": WARMGREY}
BUMP_ORDER = ["patch", "minor", "major", "grouped"]
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 10,
    "axes.labelsize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "legend.fontsize": 8, "axes.edgecolor": WARMGREY, "text.color": "#333333",
    "axes.labelcolor": "#333333", "xtick.color": "#333333", "ytick.color": "#333333",
})

# ---------- load frozen data + assertions ----------
frozen_path = os.path.join(DATA, "frozen_prs.csv")
sha = hashlib.sha256(open(frozen_path, "rb").read()).hexdigest()
assert sha == "05afcccf19564083d6f3bcb7bc45e385c1be6cabb38e962d093893fab057a902", sha
rows = list(csv.DictReader(open(frozen_path)))
R = json.load(open(os.path.join(DATA, "results.json")))

primary = [r for r in rows if r["in_primary_window"] == "True"]
single = [r for r in primary if r["bump_type"] in ("major", "minor", "patch")]
assert len(primary) == 822, len(primary)
assert len(single) == 531, len(single)
assert R["n_prs_primary_window"] == 822 and R["n_single_primary"] == 531
assert abs(R["major_vs_patch_pooled"]["rr"] - 0.9725) < 0.001
assert abs(R["major_vs_patch_pooled"]["hi"] - 1.4898) < 0.001
assert abs(R["detectable_rr_80pct"] - 1.6548) < 0.001
assert abs(R["major_vs_patch_holdout"]["rr"] - 0.9858) < 0.001
assert abs(R["grouped_vs_patch"]["rr"] - 1.4647) < 0.001
assert R["verdict"] == "NOT_SUPPORTED"
counts = Counter(r["bump_type"] for r in single)
assert counts == {"major": 75, "minor": 208, "patch": 248}, counts
obs = [r for r in primary if r["ci_observed"] == "True"]
assert len(obs) == 822, len(obs)

def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), dpi=300)
    plt.close(fig)
    print("wrote", name)

def wilson(k, n, z=1.959964):
    if n == 0: return (0.0, 0.0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))

def rr_ci(a, n1, c, n0):
    a, c = max(a, 0.5), max(c, 0.5)
    rr = (a / n1) / (c / n0)
    se = math.sqrt(1 / a - 1 / n1 + 1 / c - 1 / n0)
    return rr, rr * math.exp(-1.959964 * se), rr * math.exp(1.959964 * se)

# ---------- Fig.1 framework ----------
fig, ax = plt.subplots(figsize=(7.2, 2.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 3.2); ax.axis("off")
stages = ["Upstream\nrelease", "Dependabot\nscan & group", "Pull request\ncreation", "CI checks\n(check-runs / status)", "Merge /\nclose outcome"]
for i, s in enumerate(stages):
    x = 0.15 + i * 1.98
    col = OLIVE if i == 4 else NAVY
    ax.add_patch(FancyBboxPatch((x, 0.55), 1.72, 1.05, boxstyle="round,pad=0.02,rounding_size=0.06",
                                fc="white", ec=col, lw=1.6))
    ax.text(x + 0.86, 1.07, s, ha="center", va="center", fontsize=8, color=col, weight="bold")
    if i < 4:
        ax.annotate("", xy=(x + 1.94, 1.07), xytext=(x + 1.74, 1.07),
                    arrowprops=dict(arrowstyle="->", color=GREYBLUE, lw=1.4))
obs_labels = [(1, "Obs. 1\ntitle version\n(bump type)"), (2, "Obs. 2\nhead SHA\ncheck conclusions"), (3, "Obs. 3\nmerged / closed\n+ time to merge")]
for i, lab in obs_labels:
    x = 0.15 + i * 1.98 + 0.86
    ax.add_patch(Polygon([(x, 2.95), (x + 0.62, 2.45), (x, 1.95), (x - 0.62, 2.45)], closed=True,
                         fc="white", ec=BRICK, lw=1.4))
    ax.text(x, 2.45, lab, ha="center", va="center", fontsize=6.2, color=BRICK)
    ax.plot([x, x], [1.62, 1.93], color=WARMGREY, ls=":", lw=1.2)
ax.text(5, 0.18, "15 repositories  ·  primary window 2026-04-01 to 2026-11-30  ·  GitHub REST/GraphQL records (frozen)",
        ha="center", fontsize=7.5, color=WARMGREY)
save(fig, "fig01.pdf")

# ---------- Fig.2 logic / decision gates ----------
fig, ax = plt.subplots(figsize=(7.2, 3.8))
ax.set_xlim(0, 10); ax.set_ylim(0, 4.4); ax.axis("off")
def box(x, y, w, h, text, ec, fs=8.0, tc="#333333"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06", fc="white", ec=ec, lw=1.4))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc)
def arrow(x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", color=GREYBLUE, lw=1.2))
box(3.1, 3.55, 3.8, 0.75, "H1: major bumps fail CI at\nRR $\\geq$ 1.8 vs patch bumps", NAVY)
box(0.3, 2.15, 2.9, 0.9, "Gate 1: pooled RR $\\geq$ 1.8\nobserved 0.97  ✗", BRICK)
box(3.55, 2.15, 2.9, 0.9, "Gate 2: 95% CI lower bound $>$ 1.2\nobserved 0.63  ✗", BRICK)
box(6.8, 2.15, 2.9, 0.9, "Gate 3: holdout RR $\\geq$ 1.3\nobserved 0.99  ✗", BRICK)
arrow(4.2, 3.55, 1.9, 3.07); arrow(5.0, 3.55, 5.0, 3.07); arrow(5.8, 3.55, 8.1, 3.07)
box(0.3, 0.85, 2.9, 0.85, "SUPPORTED\n(all three gates)", OLIVE)
box(3.55, 0.85, 2.9, 0.85, "NOT SUPPORTED\n(any gate fails)  ← outcome", BRICK)
box(6.8, 0.85, 2.9, 0.85, "INCONCLUSIVE\n(major n<40 or patch n<80)", WARMGREY)
arrow(1.7, 2.15, 1.7, 1.72); arrow(5.0, 2.15, 5.0, 1.72); arrow(8.2, 2.15, 8.2, 1.72)
ax.text(5, 0.45, "Power check: major n = 75, patch n = 248; detectable RR at 80% power = 1.65 < 1.8  →  informative negative",
        ha="center", fontsize=7.5, color=WARMGREY)
ax.text(5, 0.12, "Side questions: RQ2 merge outcomes  ·  RQ3 grouped updates and 0.x sensitivity", ha="center", fontsize=7.5, color=WARMGREY)
save(fig, "fig02.pdf")

# ---------- Fig.3 per-repo composition ----------
repos = sorted({r["repo"] for r in primary}, key=lambda x: -sum(1 for r in primary if r["repo"] == x))
fig, ax = plt.subplots(figsize=(7.2, 4.2))
left = np.zeros(len(repos))
for bt in ["major", "minor", "patch", "grouped", "unparsed"]:
    vals = [sum(1 for r in primary if r["repo"] == rp and r["bump_type"] == bt) for rp in repos]
    ax.barh(repos, vals, left=left, color=BUMP_COLORS[bt], label=bt)
    left += np.array(vals)
for i, rp in enumerate(repos):
    n = sum(1 for r in primary if r["repo"] == rp)
    ax.text(n + 4, i, str(n), va="center", fontsize=7.5)
ax.set_xlabel("Dependabot PRs in primary window (2026-04-01 to 2026-11-30)")
ax.invert_yaxis(); ax.legend(ncol=5, loc="lower right", frameon=False)
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig03.pdf")

# ---------- Fig.4 retention boundary ----------
months = defaultdict(lambda: [0, 0])
seen = set()
for fn in ["prs_graphql.jsonl", "prs_graphql_ext.jsonl"]:
    for line in open(os.path.join(DATA, fn)):
        d = json.loads(line)
        if d["key"] in seen: continue
        seen.add(d["key"])
        m = d["created_at"][:7]
        months[m][1] += 1
        if int(d["contexts_total"]) > 0: months[m][0] += 1
ms = sorted(m for m in months if "2024-01" <= m <= "2026-11")
share = [months[m][0] / months[m][1] for m in ms]
fig, ax = plt.subplots(figsize=(7.2, 3.2))
ax.bar(range(len(ms)), share, color=[OLIVE if m >= "2026-04" else WARMGREY for m in ms])
ax.axhline(1.0, color=NAVY, lw=0.8, ls="--")
ax.set_xticks(range(0, len(ms), 3)); ax.set_xticklabels([ms[i] for i in range(0, len(ms), 3)], rotation=45, ha="right")
ax.set_ylabel("Share of PRs with any\nretained check context")
ax.set_ylim(0, 1.08)
ax.annotate("primary window starts 2026-04\n(CI observability 100%)", xy=(ms.index("2026-04"), 1.0),
            xytext=(ms.index("2026-04") - 13, 0.72), fontsize=7.5,
            arrowprops=dict(arrowstyle="->", color=BRICK), color=BRICK)
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig04.pdf")

# ---------- Fig.5 fail rates ----------
fig, ax = plt.subplots(figsize=(6.4, 3.4))
for i, bt in enumerate(BUMP_ORDER):
    sub = [r for r in primary if r["bump_type"] == bt]
    k = sum(1 for r in sub if r["ci_failed"] == "True"); n = len(sub)
    lo, hi = wilson(k, n); p = k / n
    ax.bar(i, p, color=BUMP_COLORS[bt], width=0.62)
    ax.errorbar(i, p, yerr=[[p - lo], [hi - p]], color=WARMGREY, capsize=4, lw=1.2)
    ax.text(i, hi + 0.015, f"{p:.1%}\n({k}/{n})", ha="center", fontsize=7.5)
ax.set_xticks(range(4)); ax.set_xticklabels(BUMP_ORDER)
ax.set_ylabel("CI failure rate (Wilson 95% CI)"); ax.set_ylim(0, 0.55)
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig05.pdf")

# ---------- CMH with RBG variance ----------
def cmh_rr_ci():
    num = den = 0.0; terms = []
    for rp in sorted({r["repo"] for r in single}):
        a = sum(1 for r in single if r["repo"] == rp and r["bump_type"] == "major" and r["ci_failed"] == "True")
        n1 = sum(1 for r in single if r["repo"] == rp and r["bump_type"] == "major")
        c = sum(1 for r in single if r["repo"] == rp and r["bump_type"] == "patch" and r["ci_failed"] == "True")
        n0 = sum(1 for r in single if r["repo"] == rp and r["bump_type"] == "patch")
        N = n1 + n0
        if N == 0 or n1 == 0 or n0 == 0: continue
        m1 = a + c
        R_i = a * n0 / N; S_i = c * n1 / N
        P_i = (n1 + n0) / N  # =1 placeholder replaced below
        P_i = (n1 + (n0 - c) + (a + (n1 - a))) / N  # unused; RBG uses standard terms below
        terms.append((a, n1, c, n0, N, m1, R_i, S_i))
        num += R_i; den += S_i
    rr = num / den
    # Robins-Breslow-Greenland variance of ln(RR_MH)
    t1 = t2 = t3 = 0.0
    for a, n1, c, n0, N, m1, R_i, S_i in terms:
        P = (n1 + n0) / N
        t1 += ((n1 * n0 * m1 - a * c * N) / (N * N)) if N else 0
        t2 += (R_i * (n0 - c) / n0 + S_i * (n1 - a) / n1) / 2 if n0 and n1 else 0
        t3 += R_i * S_i
    var = t1 / (2 * num * num) + t2 / (2 * num * den) + t3 / (2 * den * den)
    se = math.sqrt(var)
    return rr, rr * math.exp(-1.959964 * se), rr * math.exp(1.959964 * se)

cmh = cmh_rr_ci()
assert abs(cmh[0] - R["cmh_rr_by_repo"]) < 0.01, (cmh, R["cmh_rr_by_repo"])

def forest(items, fname, xlabel="Risk ratio (major vs patch, log scale)"):
    fig, ax = plt.subplots(figsize=(7.2, 0.55 * len(items) + 1.2))
    ys = list(range(len(items)))[::-1]
    for y, (lab, rr, lo, hi) in zip(ys, items):
        ax.plot([lo, hi], [y, y], color=GREYBLUE, lw=1.6)
        ax.plot([lo, lo], [y - 0.18, y + 0.18], color=GREYBLUE, lw=1.2)
        ax.plot([hi, hi], [y - 0.18, y + 0.18], color=GREYBLUE, lw=1.2)
        ax.plot(rr, y, "o", color=NAVY, ms=6)
        ax.text(hi * 1.12, y, f"{rr:.2f} [{lo:.2f}, {hi:.2f}]", va="center", fontsize=7.5)
    ax.axvline(1.0, color=WARMGREY, lw=1.0)
    ax.axvline(1.8, color=BRICK, lw=1.2, ls="--")
    ax.text(1.8, len(items) - 0.35, " gate 1.8", color=BRICK, fontsize=7.5, va="bottom")
    ax.set_yticks(ys); ax.set_yticklabels([i[0] for i in items])
    ax.set_xscale("log"); ax.set_xlabel(xlabel)
    ax.set_xlim(0.18, 9)
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, fname)

p, d, h = R["major_vs_patch_pooled"], R["major_vs_patch_dev"], R["major_vs_patch_holdout"]
forest([("Pooled (20/75 vs 68/248)", p["rr"], p["lo"], p["hi"]),
        ("Dev repositories (7/25 vs 20/66)", d["rr"], d["lo"], d["hi"]),
        ("Holdout repositories (13/50 vs 48/182)", h["rr"], h["lo"], h["hi"]),
        ("CMH common RR (repo-stratified)", cmh[0], cmh[1], cmh[2]),
        ("0.x-adjusted", R["major_vs_patch_0xadj"]["rr"], R["major_vs_patch_0xadj"]["lo"], R["major_vs_patch_0xadj"]["hi"])],
       "fig06.pdf")

# ---------- Fig.7 per-repo forest ----------
per = list(csv.DictReader(open(os.path.join(DATA, "tables", "per_repo.csv"))))
items = []
for r in per:
    if r["rr"]:
        items.append((f"{r['repo']} (maj {r['major_fail']}/{r['major_n']}, pat {r['patch_fail']}/{r['patch_n']})",
                      float(r["rr"]), float(r["rr_lo"]), float(r["rr_hi"])))
items.sort(key=lambda x: x[1])
fig, ax = plt.subplots(figsize=(7.2, 0.5 * len(items) + 1.4))
ys = list(range(len(items)))
for y, (lab, rr, lo, hi) in zip(ys, items):
    lo_c, hi_c = max(lo, 0.02), min(hi, 200)
    ax.plot([lo_c, hi_c], [y, y], color=GREYBLUE, lw=1.4)
    ax.plot(min(max(rr, 0.02), 200), y, "o", color=NAVY, ms=5)
ax.axvline(1.0, color=WARMGREY, lw=1.0); ax.axvline(1.8, color=BRICK, lw=1.1, ls="--")
ax.set_yticks(ys); ax.set_yticklabels([i[0] for i in items], fontsize=7)
ax.set_xscale("log"); ax.set_xlim(0.02, 200)
ax.set_xlabel("Per-repository risk ratio, major vs patch (log scale; wide intervals reflect small cells)")
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig07.pdf")

# ---------- Fig.8 ecosystems ----------
ecos = ["npm", "github-actions", "maven", "pip"]
fig, axes = plt.subplots(1, 4, figsize=(7.2, 3.2), sharey=True)
for ax, eco in zip(axes, ecos):
    for j, bt in enumerate(["patch", "major"]):
        sub = [r for r in single if r["ecosystem"] == eco and r["bump_type"] == bt]
        k = sum(1 for r in sub if r["ci_failed"] == "True"); n = len(sub)
        if n == 0: continue
        lo, hi = wilson(k, n); pp = k / n
        ax.bar(j, pp, color=BUMP_COLORS[bt], width=0.6)
        ax.errorbar(j, pp, yerr=[[pp - lo], [hi - pp]], color=WARMGREY, capsize=3, lw=1.0)
        ax.text(j, hi + 0.03, f"{k}/{n}", ha="center", fontsize=6.5)
    e = R["by_ecosystem_major_vs_patch"][eco]
    note = f"RR {e['rr']:.2f} [{e['lo']:.2f}, {e['hi']:.2f}]" if eco in ("npm", "github-actions") else "rates only\n(small major n)"
    ax.set_title(f"{eco}\n{note}", fontsize=7.5)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["patch", "major"], fontsize=7)
    ax.set_ylim(0, 1.05); ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("CI failure rate")
save(fig, "fig08.pdf")

# ---------- Fig.9 monthly ----------
mc = list(csv.DictReader(open(os.path.join(DATA, "tables", "monthly_counts.csv"))))
fig, ax = plt.subplots(figsize=(7.2, 3.4))
x = np.arange(len(mc)); left = np.zeros(len(mc))
for bt in ["major", "minor", "patch", "grouped"]:
    vals = np.array([int(r[f"{bt}_n"]) for r in mc], dtype=float)
    ax.bar(x, vals, bottom=left, color=BUMP_COLORS[bt], label=bt)
    left += vals
ax2 = ax.twinx()
fr = [(sum(int(r[f"{bt}_fail"]) for bt in ["major", "minor", "patch", "grouped"])) /
      (sum(int(r[f"{bt}_n"]) for bt in ["major", "minor", "patch", "grouped"])) for r in mc]
ax2.plot(x, fr, color=BRICK, marker="o", lw=1.6, label="overall failure rate")
ax2.set_ylim(0, 0.6); ax2.set_ylabel("Overall CI failure rate", color=BRICK)
ax.set_xticks(x); ax.set_xticklabels([r["month"] for r in mc], rotation=30, ha="right")
ax.set_ylabel("PRs per month (single-dependency + grouped)")
ax.legend(ncol=5, loc="upper left", frameon=False)
ax.spines[["top"]].set_visible(False)
save(fig, "fig09.pdf")

# ---------- Fig.10 outcomes ----------
fig, ax = plt.subplots(figsize=(6.4, 3.4))
w = 0.36
for i, bt in enumerate(BUMP_ORDER + ["unparsed"]):
    sub = [r for r in primary if r["bump_type"] == bt]
    m = sum(1 for r in sub if r["merged"] == "True") / len(sub)
    cu = sum(1 for r in sub if r["state"] == "CLOSED" and r["merged"] != "True") / len(sub)
    ax.bar(i - w / 2, m, w, color=OLIVE, label="merged" if i == 0 else None)
    ax.bar(i + w / 2, cu, w, color=BRICK, label="closed unmerged" if i == 0 else None)
    ax.text(i - w / 2, m + 0.015, f"{m:.0%}", ha="center", fontsize=7)
    ax.text(i + w / 2, cu + 0.015, f"{cu:.0%}", ha="center", fontsize=7)
ax.set_xticks(range(5)); ax.set_xticklabels(BUMP_ORDER + ["unparsed"])
ax.set_ylabel("Share of PRs"); ax.set_ylim(0, 0.72); ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig10.pdf")

# ---------- Fig.11 time to merge ----------
fig, ax = plt.subplots(figsize=(6.4, 3.4))
data = []
for bt in BUMP_ORDER + ["unparsed"]:
    vals = [float(r["hours_to_merge"]) for r in primary
            if r["bump_type"] == bt and r["merged"] == "True" and r["hours_to_merge"]]
    data.append(np.log10(np.maximum(vals, 0.01)))
bp = ax.boxplot(data, patch_artist=True, labels=BUMP_ORDER + ["unparsed"], medianprops=dict(color=BRICK, lw=1.4))
for patch, bt in zip(bp["boxes"], BUMP_ORDER + ["unparsed"]):
    patch.set_facecolor(BUMP_COLORS[bt]); patch.set_alpha(0.75)
ax.set_ylabel("log10 hours to merge (merged PRs only)")
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig11.pdf")

# ---------- Fig.12 CI x outcome ----------
fig, ax = plt.subplots(figsize=(6.4, 3.2))
for i, failed in enumerate([True, False]):
    sub = [r for r in primary if (r["ci_failed"] == "True") == failed]
    m = sum(1 for r in sub if r["merged"] == "True") / len(sub)
    cu = sum(1 for r in sub if r["state"] == "CLOSED" and r["merged"] != "True") / len(sub)
    op = 1 - m - cu
    ax.barh(i, m, color=OLIVE, label="merged" if i == 0 else None)
    ax.barh(i, cu, left=m, color=BRICK, label="closed unmerged" if i == 0 else None)
    ax.barh(i, op, left=m + cu, color=WARMGREY, label="open" if i == 0 else None)
    ax.text(m / 2, i, f"{m:.1%}", ha="center", va="center", color="white", fontsize=8)
    ax.text(m + cu / 2, i, f"{cu:.1%}", ha="center", va="center", color="white", fontsize=8)
ax.set_yticks([0, 1]); ax.set_yticklabels(["CI failed (n=276)", "CI passed (n=546)"])
ax.set_xlabel("Share of PRs"); ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, -0.32), frameon=False)
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig12.pdf")

# ---------- Fig.13 grouped strata ----------
def rate(sub):
    k = sum(1 for r in sub if r["ci_failed"] == "True"); n = len(sub)
    lo, hi = wilson(k, n)
    return k, n, (k / n if n else 0), lo, hi
groups = [
    ("patch (all)", [r for r in primary if r["bump_type"] == "patch"]),
    ("grouped (all)", [r for r in primary if r["bump_type"] == "grouped"]),
    ("grouped, dev repos", [r for r in primary if r["bump_type"] == "grouped" and r["split"] == "dev"]),
    ("grouped, holdout repos", [r for r in primary if r["bump_type"] == "grouped" and r["split"] == "holdout"]),
    ("grouped, webpack", [r for r in primary if r["bump_type"] == "grouped" and r["repo"] == "webpack/webpack"]),
    ("grouped, all other repos", [r for r in primary if r["bump_type"] == "grouped" and r["repo"] != "webpack/webpack"]),
]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
for i, (lab, sub) in enumerate(groups):
    k, n, pp, lo, hi = rate(sub)
    col = BRICK if "patch" in lab else OLIVE
    ax.barh(i, pp, color=col, height=0.55)
    ax.errorbar(pp, i, xerr=[[pp - lo], [hi - pp]], color=WARMGREY, capsize=3, lw=1.1)
    ax.text(hi + 0.015, i, f"{pp:.1%} ({k}/{n})", va="center", fontsize=7.5)
ax.set_yticks(range(len(groups))); ax.set_yticklabels([g[0] for g in groups])
ax.set_xlabel("CI failure rate (Wilson 95% CI)")
ax.invert_yaxis(); ax.set_xlim(0, 0.62)
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig13.pdf")

# ---------- Fig.14 sensitivity forest ----------
o = R["orig_window_apr_jun_major_vs_patch"]; ew = R["exclude_webpack_major_vs_patch"]
forest([("Pooled (primary)", p["rr"], p["lo"], p["hi"]),
        ("0.x-adjusted", R["major_vs_patch_0xadj"]["rr"], R["major_vs_patch_0xadj"]["lo"], R["major_vs_patch_0xadj"]["hi"]),
        ("Excluding webpack", ew["rr"], ew["lo"], ew["hi"]),
        ("Original sub-window 2026-04..06", o["rr"], o["lo"], o["hi"]),
        ("CMH common RR", cmh[0], cmh[1], cmh[2]),
        ("CI-unobserved bounds (u=0: degenerate)", p["rr"], p["lo"], p["hi"])],
       "fig14.pdf")

# ---------- Fig.15 failing checks ----------
fc = [r for r in csv.DictReader(open(os.path.join(DATA, "tables", "fail_check_names.csv")))
      if not r["check_name"].startswith("(beyond")]
fc = fc[:15][::-1]
def short(name):
    return (name.replace("Basic validation / build (ubuntu-latest)", "Validation build (Ubuntu)")
                .replace("Basic validation / build (windows-latest)", "Validation build (Windows)")
                .replace("Basic validation / build (macos-latest)", "Validation build (macOS)")
                .replace("Check dist/ / check-dist", "check-dist")
                .replace("Dependencies Check", "Dependencies check")
                .replace("Compile & Hygiene", "Compile & hygiene"))
fig, ax = plt.subplots(figsize=(7.2, 4.4))
ax.barh([short(r["check_name"]) for r in fc], [int(r["n_prs_with_this_failure"]) for r in fc], color=GREYBLUE)
ax.tick_params(axis="y", labelsize=7.5)
for i, r in enumerate(fc):
    ax.text(int(r["n_prs_with_this_failure"]) + 0.7, i, r["n_prs_with_this_failure"], va="center", fontsize=7.5)
ax.set_xlabel("Primary-window PRs whose final head includes this failing check")
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig15.pdf")

# ---------- Fig.16 power curve ----------
n1, n0, p0 = 75, 248, R["patch_baseline_fail_rate"]
def power(rr):
    p1 = min(rr * p0, 0.999)
    se = math.sqrt(1 / (n1 * p1) - 1 / n1 + 1 / (n0 * p0) - 1 / n0)
    z = math.log(rr) / se
    return 0.5 * (1 + math.erf((z - 1.959964) / math.sqrt(2))) + 0.5 * (1 + math.erf((-z - 1.959964) / math.sqrt(2)))
rrs = np.linspace(1.0, 3.0, 200)
pw = [power(r) for r in rrs]
det = R["detectable_rr_80pct"]
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.plot(rrs, pw, color=NAVY, lw=1.8)
ax.axhline(0.8, color=WARMGREY, ls="--", lw=1.0)
ax.axvline(det, color=OLIVE, ls="--", lw=1.2)
ax.axvline(1.8, color=BRICK, ls="--", lw=1.2)
ax.axvline(p["hi"], color=GREYBLUE, ls=":", lw=1.4)
ax.plot(det, 0.8, "o", color=OLIVE, ms=5)
ax.text(det + 0.04, 0.83, f"detectable RR {det:.2f}", fontsize=7.5, color=OLIVE)
ax.text(1.8 + 0.04, 0.94, "gate 1.8", fontsize=7.5, color=BRICK)
ax.plot(p["hi"], power(p["hi"]), "o", color=NAVY, ms=5)
ax.text(p["hi"] - 0.03, power(p["hi"]) - 0.09, f"observed CI upper {p['hi']:.2f}", fontsize=7.5, color=NAVY, ha="right")
ax.set_xlabel("True risk ratio (major vs patch)"); ax.set_ylabel("Power (two-sided α = 0.05)")
ax.set_ylim(0, 1.02)
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig16.pdf")

print("ALL_FIGURES_DONE frozen_sha256=", sha)
