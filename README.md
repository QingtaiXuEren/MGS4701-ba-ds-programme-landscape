# BA/DS Master's Programme Landscape 2026

<p>
<img alt="records" src="https://img.shields.io/badge/records-152%20(148%20programmes)-1f6feb">
<img alt="regions" src="https://img.shields.io/badge/regions-4-1f6feb">
<img alt="validation" src="https://img.shields.io/badge/validation-kappa%200.30-2ea043">
<img alt="release" src="https://img.shields.io/badge/release-final-orange">
<img alt="python" src="https://img.shields.io/badge/python-3.12%2B-3776ab">
<img alt="license" src="https://img.shields.io/badge/license-MIT%20%2B%20CC%20BY%204.0-lightgrey">
</p>

## What this project is

**In one paragraph.** We collected 152 master's programme records in Business Analytics and Data Science
from the official pages of universities in North America, Europe, Asia and Oceania between 26 September
and 31 October 2026, cleaned them to 152 analysis records covering 148 distinct programmes, and asked two
questions of them: how the programmes differ in curriculum, prerequisites, test policy, tuition, duration
and public outcome reporting; and which 8–12 of them form a defensible application portfolio for a WKU
Business Analytics graduate applying in October–December 2026. We hand-coded the two decision-critical
admissions fields twice to measure how reliable they are, decomposed a regional curriculum gap into
"different mix of school types" versus "different curriculum inside the same type of school", and solved
the shortlist as a constrained selection problem that stays stable across five different weightings. The
result is a descriptive picture where quantitative training is near-universal and the business layer is
not, plus a ten-programme portfolio with a pre-registered success measure — and an explicit statement that
the data cannot support causal claims about regions or school types.

📄 **Report:** [`report/15_final_group_report.doc`](report/15_final_group_report.doc) (submit this) ·
[`.docx`](report/15_final_group_report.docx) · [`.pdf`](report/15_final_group_report.pdf)
🏷️ **Release:** tag [`final`](https://github.com/QingtaiXuEren/MGS4701-ba-ds-programme-landscape/releases/tag/final)

---

## Headline results

| | |
|---|---|
| Analysis records | **152** (from 155 raw; 3 same-year duplicates removed, 1 country–region correction) |
| Distinct programmes | **148** — four programmes appear once per intake year |
| Regional coverage | Europe 50 · Asia 45 · North America 41 · Oceania 16 |
| Collection window | 26 September – 31 October 2026 |
| Validated fields | `test_policy`, `prerequisite_status` (40 double-coded items) |
| Inter-coder κ | test policy **0.301** · prerequisites **0.299** (Not reported retained) |
| Shortlist | **10** programmes meeting every observed gate |

**Finding 1 — Quantitative core is near-universal; business framing is not.** Statistics is required/core in 86.0% of coded records, programming 83.8%, machine learning 82.9%, but business analytics only 55.9% and data visualisation 45.5%. Business-analytics content tracks college type: 96.6% in business schools versus 8.7% in engineering/CS units.

**Finding 2 — Test policy is mostly unrecorded, not permissive.** GRE/GMAT policy is unreported for 90 of 152 records. Among the 62 that state a policy, only 7 require a test; 31 are optional and 10 are conditional waivers.

**Finding 3 — Outcome reporting is the sharpest regional divide.** Official employment outcomes are published for 40 records, explicitly absent for 40, and unknown for 72 — with reporting concentrated in North America.

**Finding 4 — Duration clusters at 12 months, except Oceania.** Regional medians are 12 months in Asia, Europe and North America, and 24 months in Oceania (n=15).

![Core curriculum prevalence by region](figures/02_core_curriculum_by_region.png)

![GRE/GMAT policy by region](figures/04_test_policy_by_region.png)

## Validation, stated plainly

The validation design is deliberately narrow so that the numbers mean something:

- `test_policy` was coded for all 152 records by coder A; `prerequisite_status` for all 152 by coder B.
- Both coders independently coded the same **40 region-stratified overlap items** on both fields.
- **35 label disagreements** and **7 within-coder main/overlap conflicts** were preserved and adjudicated; **0** remain unresolved. Adjudication was not used to manufacture a high agreement statistic — the pre-adjudication kappa below is the reported reliability.

| Field | NR treatment | Paired n | Agreement | Cohen's κ |
|---|---|---:|---:|---:|
| test_policy | included | 40 | 52.5% | 0.301 |
| test_policy | excluded | 12 | 33.3% | 0.135 |
| prerequisite_status | included | 40 | 60.0% | 0.299 |
| prerequisite_status | excluded | 28 | 82.1% | 0.483 |

Two honest caveats:

1. **Agreement is moderate at best.** κ ≈ 0.30 on the full label set means these two fields should be read as indicative, not precise. The disagreement tables are shipped rather than hidden.
2. **This is not automated-extraction accuracy.** The dataset carries no row/field-level machine provenance, so comparisons with stored values are reported as *recorded-label agreement* (test policy 78.9%, prerequisites 46.1% with NR included) — never as extraction accuracy.

Only these two fields are validated. Curriculum flags, tuition, duration, work experience and outcome reporting remain descriptive.

## The recommended portfolio

17 distinct programmes clear all five gates (non-business applicants explicitly
eligible; no mandatory work experience; GRE/GMAT optional, not required, or conditionally waivable; at
least one deadline on or after 1 October 2026; a live official source). A missing value fails its gate
rather than counting in a programme's favour. Ten of them are selected by maximising a stated utility
over prerequisites, test policy, tuition and outcome reporting; the same ten survive all five
weightings tested, so the choice is not an artefact of one weighting.

| # | Programme | Region | Earliest deadline | Tuition | Utility |
|---|---|---|---|---:|---:|
| 1 | Purdue University - Master of Science in Business Analytics and Information Management | North America | 2026-12-15 | 56,700 USD | 0.90 |
| 2 | University of Washington - Master of Science in Business Analytics | North America | 2026-10-20 | 62,955 USD | 0.75 |
| 3 | Northwestern University - Master of Science in Machine Learning and Data Science (MLDS) | North America | Priority: 2026-12-01 | 94,648 USD | 0.74 |
| 4 | University of Wisconsin-Madison - Master of Science in Data Science | North America | 2027/2/15 | 48,000 USD | 0.72 |
| 5 | University of Minnesota - Master of Science in Business Analytics & Artificial Intelligence (MSBAi) | North America | 2026-11-01 | 56,250 USD | 0.63 |
| 6 | The University of Texas at Austin - Master of Science in Business Analytics and Artificial Intelligence | North America | 2026-10-20 | 59,700 USD | 0.60 |
| 7 | University of Michigan - Master of Business Analytics | North America | 2026-09-11 | 72,063 USD | 0.59 |
| 8 | University of Southern California - Master of Science in Business Analytics (MSBA) | North America | 2026-11-01 | 83,853 USD | 0.56 |
| 9 | Carnegie Mellon University - Full-Time Master of Science in Business Analytics (MSBA) | North America | 2026-10-14 | 80,244 USD | 0.55 |
| 10 | Nanyang Technological University - MSc Business Analytics | Asia | 2027/3/31 | 75,210 SGD | 0.23 |

> **Provisional, not admissions advice.** 9 of the ten are North American and 1 is Asian. That tilt
> follows from where evidence is published, not from teaching quality. Deadlines, degree equivalency,
> English requirements and fee bases must each be re-checked on the official page before applying.
> Figure 10 in the report shows which choices survive a different weighting.

## Repository layout

```
.
├── data/
│   ├── raw/pilot_data_raw.csv              # 155 records as collected
│   ├── clean/pilot_data_clean.csv          # 152 analysis records (canonical)
│   ├── reference/frozen_152/               # frozen outputs the cleaning notebook asserts against
│   ├── validation/                         # blind packets, completed coder files,
│   │                                       # agreement, disagreements, adjudication log, gold set
│   └── analysis/                           # descriptive tables, eligibility pool, portfolio
├── notebooks/
│   ├── 12_cleaning_152.ipynb               # 155 -> 152, parsing, harmonisation, dedup log
│   ├── 13_validation_executed.ipynb        # coverage, kappa, recorded-label agreement, disagreements
│   ├── 14_analysis.ipynb                   # descriptive statistics, figures 1-8, eligibility pool
│   ├── 15_diagnostic_decomposition.ipynb   # regional gap: composition vs within-school-type
│   ├── 16_prescriptive_portfolio.ipynb     # constrained portfolio, 5 weightings, robustness
│   └── collection/                         # the original regional collection notebooks
├── figures/                                # 10 exported PNGs (regenerate with 14-16)
├── report/
│   ├── 15_final_group_report.doc           # final report (submission format)
│   ├── 15_final_group_report.docx
│   └── 15_final_group_report.pdf
├── scripts/
│   ├── check_integrity.py                  # 21 assertions on counts, kappa, outputs
│   ├── build_final_report.py               # rebuilds the report from the data files
│   ├── make_data_dictionary.py             # rebuilds docs/data_dictionary.md
│   └── execute_notebook.py                 # runs a notebook and stores its outputs
└── docs/
    ├── data_dictionary.md                  # every field, its type and its missing count
    ├── ai_use_log.md                       # AI use log (also Appendix B of the report)
    ├── contributions.md                    # individual contribution statement (Appendix C)
    ├── gold_set_codebook.csv               # label definitions used by both coders
    ├── coding_instructions.md              # the brief given to each coder
    ├── validation_summary.md               # report-ready validation section
    ├── validation_results_and_gold_set.xlsx
    ├── member_C_source_check_30.xlsx       # 30-link official-source audit
    └── deliverables.md                     # brief -> file map
```

## Run the analysis

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows;  source .venv/bin/activate on macOS/Linux
pip install -r requirements.txt

# run in order; each notebook finds the repository root itself
jupyter lab        # 12 -> 13 -> 14 -> 15 -> 16

# or from a terminal, writing outputs back into the notebooks
python scripts/execute_notebook.py notebooks/12_cleaning_152.ipynb
python scripts/execute_notebook.py notebooks/13_validation_executed.ipynb
python scripts/execute_notebook.py notebooks/14_analysis.ipynb
python scripts/execute_notebook.py notebooks/15_diagnostic_decomposition.ipynb
python scripts/execute_notebook.py notebooks/16_prescriptive_portfolio.ipynb

# verify the artefacts, then rebuild the report
python scripts/check_integrity.py
python scripts/build_final_report.py
```

| Step | Notebook | What it produces |
|---|---|---|
| 1 | `12_cleaning_152.ipynb` | 155 → 152 records; asserts row-by-row equality with `data/reference/frozen_152/` |
| 2 | `13_validation_executed.ipynb` | κ, coverage and disagreement tables from the completed coder files |
| 3 | `14_analysis.ipynb` | Figures 1–8, `data/analysis/rq2_eligibility_pool.csv` |
| 4 | `15_diagnostic_decomposition.ipynb` | Composition/within decomposition, Figure 9 |
| 5 | `16_prescriptive_portfolio.ipynb` | Optimal portfolio, robustness, Figure 10 |
| 6 | `scripts/build_final_report.py` | Rebuilds the DOCX report from those outputs |

The report's numbers are read from these files at build time, so a stale figure cannot survive a rebuild.

## Reference

The report cites Cohen (1960) for the kappa coefficient, Kitagawa (1955) for the decomposition, and
Landis & Koch (1977) for the agreement benchmarks. Programme evidence is the official page recorded in
`source_url` on every row; no secondary ranking data enter the analysis.

## Reading the data honestly

- **Blank means "not reported", never "not required".** 90 of 152 records do not state a GRE/GMAT policy; that is missing evidence, not permissiveness.
- **Tuition is not comparable across currencies**, and the fee basis (annual / per credit / programme total) is not recorded consistently. Currency-specific medians are reported side by side and never converted: USD 77,579 (n=32) · HKD 369,000 (n=23) · GBP 37,000 (n=21) · SGD 65,749 (n=14) · EUR 23,290 (n=12) · AUD 53,400 (n=10).
- **The frame is purposive, not representative.** QS Top 100-oriented sampling with uneven regional depth; no claim about all BA/DS programmes is warranted.
- **`year` mixes 2026 (130) and 2027 (22) labels**, read as intake years. Confirm before any year-on-year comparison.
- **Free-text fields remain un-harmonised** (`english_requirement`, `minimum_gpa`, `application_fee`, deadlines). Treat them as recorded evidence, not categories.
- **`duplicate_programme_id` is an audit flag from the 155-row file**, not a property of the 152-row table: 11 rows still carry it while only 8 belong to genuinely repeated programmes. The portfolio rule uses it to avoid listing one programme twice.
- **No causal claim is made.** The decomposition in notebook 15 separates composition from within-school-type differences; it does not identify an effect. Section 5 of the report states the four designs that would be needed.

## AI use

AI assistance (GitHub Copilot, OpenAI Codex) supported official-site review, evidence extraction, coding
drafts, validation execution, disagreement tabulation, the decomposition and portfolio notebooks, and
report production. **Both coder files contain AI-assisted work**, so the reported kappa measures agreement
between two coder submissions rather than between two unaided humans; the report says so explicitly and
does not claim automated-extraction accuracy. No kappa value or disagreement count was invented, agreement
is reported before adjudication, and all decisions are logged. Full detail:
[`docs/ai_use_log.md`](docs/ai_use_log.md). Individual contributions:
[`docs/contributions.md`](docs/contributions.md).

## License

Code and notebooks: [MIT](LICENSE). Dataset and documentation: [CC BY 4.0](LICENSE-DATA).
