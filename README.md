# Does version-bump type predict CI failure in automated dependency-update pull requests?

Replication package for the preregistered empirical study of Dependabot pull
requests in 15 active open-source repositories (npm, pip, Maven, GitHub
Actions). Headline result: bump type does not predict CI failure (major vs
patch risk ratio 0.97, 95% CI [0.63, 1.49]; preregistered gate 1.8 not met;
design detects RR 1.65 at 80% power, so the negative result is informative).

## Contents

- `data/frozen_prs.csv` — frozen pull-request dataset (2,780 rows; primary
  window 2026-04-01..2026-11-30 has 822). SHA-256
  `05afcccf19564083d6f3bcb7bc45e385c1be6cabb38e962d093893fab057a902`.
- `data/results.json` — frozen analysis results (verdict NOT_SUPPORTED).
- `data/tables/` — derived tables used by the manuscript.
- `data/frozen_prs_v1parser.csv`, `data/results_v1parser.json` — pre-correction
  parser outputs, preserved for transparency (see manuscript §4.5).
- `data/equivalence_check.json` — GraphQL/REST channel-equivalence audit (20/20).
- `scripts/` — collection (`collect*.py`), analysis (`analyze.py`,
  `extra_tables.py`), and audit (`validate_equivalence.py`,
  `recheck_truncated.py`) scripts. Analysis uses only the Python standard
  library.
- `figures/make_figures.py` — renders all 16 manuscript figures from the
  frozen data (asserts the frozen headline values before rendering);
  `figures/fig01.pdf` … `fig16.pdf` are the rendered outputs.
- `manuscript/` — LaTeX source (`ase_bump_ci.tex`, `references.tex`,
  `sn-jnl.cls`). Figures are referenced as `../figures/figNN.pdf` relative to
  `manuscript/`, matching this layout.
- `EXPERIMENT_CONTRACT.md` (+ V2–V5 amendments), `PHASE1_REPORT.md`,
  `SCOPING.md`, `LITERATURE_CHECK.md`, `FIGURE_BRIEF.md`, `JOURNAL_CHECK.md` —
  preregistration, frozen conclusions, and study documentation.

## Reproduce

```bash
python3 scripts/analyze.py        # regenerates data/results.json + tables from raw collection
python3 figures/make_figures.py   # re-renders figures (needs matplotlib, numpy)
cd manuscript && pdflatex ase_bump_ci.tex && pdflatex ase_bump_ci.tex && pdflatex ase_bump_ci.tex
```

Raw API collection files are not redistributed; `scripts/collect*.py` re-runs
the collection against the public GitHub API (repository frame and windows in
`EXPERIMENT_CONTRACT.md`). Pull-request states drift over time; the frozen
CSV records the state at collection (December 2026).

## Notes

- Primary-window CI observability is 100% (822/822); check contexts for
  earlier pull requests have been purged by the platform, which fixes the
  primary window start at 2026-04-01 (manuscript Figure 3).
- The initial title parser missed conventional-commit prefixes; the
  preregistered audit clause triggered a correction and full re-run. Both
  result versions are included.
