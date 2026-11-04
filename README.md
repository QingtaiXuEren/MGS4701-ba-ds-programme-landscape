# BA/DS Master's Programme Landscape 2026

**A reproducible pilot dataset and analysis of Business Analytics and Data Science master's programmes across four regions — 152 verified records, two-field human validation with Cohen's kappa, and an explicit fit model for shortlisting.**

<p>
<img alt="records" src="https://img.shields.io/badge/records-152%20(148%20programmes)-1f6feb">
<img alt="regions" src="https://img.shields.io/badge/regions-4-1f6feb">
<img alt="validation" src="https://img.shields.io/badge/validation-40%20double--coded-2ea043">
<img alt="python" src="https://img.shields.io/badge/python-3.11%2B-3776ab">
<img alt="license" src="https://img.shields.io/badge/license-MIT%20%2B%20CC%20BY%204.0-lightgrey">
</p>

---

## Why this repository exists

Choosing a master's programme is usually done with anecdotes and rankings. This project replaces that with a small, auditable dataset: every row is a programme-year tied to an official university page, every derived figure comes from a notebook, and the two most decision-relevant fields were independently hand-coded so the measurement itself can be checked.

Two questions drive it:

- **RQ1** — How do BA and DS master's programmes in North America, Europe, Asia and Oceania differ in curriculum composition, prerequisites, test policy, tuition, duration and public reporting of outcomes, and how does that vary by region, school type and college type?
- **RQ2** — Which 8–12 programmes form a defensible shortlist for a WKU BA graduate applying between October and December 2026, under explicit fit criteria?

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

## The shortlist

Ten programmes pass every observed gate: explicit non-business eligibility, no mandatory work experience, GRE/GMAT optional/not required/conditionally waived, at least one deadline on or after 1 October 2026, and a live official source URL. Missing values fail a gate rather than scoring in a programme's favour.

| # | Programme | Deadline(s) | Tuition |
|---|---|---|---:|
| 1 | Purdue University — MS Business Analytics & Information Management | 2026-12-15; 2027-04-01 | 56,700 USD |
| 2 | Northwestern University — MS Machine Learning & Data Science | 2026-12-01; 2027-01-15 | 94,648 USD |
| 3 | University of Washington — MS Business Analytics | 2026-10-20; 2027-01-05 | 62,955 USD |
| 4 | MIT — Master of Business Analytics | 2027-01-05 | 96,884 USD |
| 5 | UC San Diego — MS Business Analytics | 2026-10-01 → 2027-05-15 | 78,550 USD |
| 6 | University of Minnesota — MS Business Analytics & AI | 2026-11-01 → 2027-05-15 | 56,250 USD |
| 7 | University of Michigan — Master of Business Analytics | 2026-09-11 → 2027-05-14 | 72,063 USD |
| 8 | UT Austin — MS Business Analytics & AI | 2026-10-20 → 2027-05-11 | 59,700 USD |
| 9 | UW–Madison — MS Data Science | 2027-02-15 | 48,000 USD |
| 10 | Carnegie Mellon — Full-Time MS Business Analytics | 2026-10-14 → 2027-03-03 | 80,244 USD |

> **Provisional, not advice.** All ten are North American: that reflects the recorded evidence and reporting completeness of this pilot, not a judgement that other regions lack suitable programmes. Deadlines, degree equivalency, English requirements and fee bases must each be re-checked on the official page before applying.

## Repository layout

```
.
├── data/
│   ├── raw/pilot_data_raw.csv              # 155 records as collected
│   ├── clean/pilot_data_clean.csv          # 152 analysis records (canonical)
│   ├── reference/frozen_152/               # frozen outputs the cleaning notebook asserts against
│   ├── validation/                         # blind packets, completed coder files,
│   │                                       # agreement, disagreements, adjudication log, gold set
│   └── analysis/                           # descriptive tables, eligibility pool, shortlist
├── notebooks/
│   ├── 12_cleaning_152.ipynb               # 155 → 152, parsing, harmonisation, dedup log
│   ├── 13_validation_executed.ipynb        # coverage, kappa, recorded-label agreement, disagreements
│   └── 14_analysis.ipynb                   # descriptive statistics, 7 figures, RQ2 shortlist
├── figures/                                # exported PNGs (regenerate with 14_analysis)
├── report/
│   ├── 15_final_group_report.pdf           # final submitted report
│   └── 15_final_group_report.docx
└── docs/
    ├── data_dictionary.md                  # every field, its type and its missing count
    ├── gold_set_codebook.csv               # label definitions used by both coders
    ├── coding_instructions.md              # the brief given to each coder
    ├── validation_summary.md               # report-ready validation section
    ├── validation_results_and_gold_set.xlsx
    ├── member_C_source_check_30.xlsx       # 30-link official-source audit
    └── deliverables.md                     # marking-criteria → file map
```

## Reproduce it

```bash
python -m venv .venv && .venv\Scripts\activate     # Windows
pip install -r requirements.txt

jupyter lab        # then run the notebooks in order: 12 → 13 → 14
```

The notebooks locate the project root themselves (or honour `BA_DS_PROJECT_ROOT`), so they run from the repository root or from `notebooks/`. `12_cleaning_152.ipynb` re-derives the 152 records from the raw file and asserts row-by-row equality against `data/reference/frozen_152/`; `13_validation_executed.ipynb` recomputes every agreement figure from the completed coder files; `14_analysis.ipynb` regenerates all seven figures and the shortlist CSV.

Verified on Python 3.12.10 with pandas 3.1.0, numpy 2.5.4 and matplotlib 3.11.2.

## Reading the data honestly

- **Blank means "not reported", never "not required".** 90 of 152 records do not state a GRE/GMAT policy; that is missing evidence, not permissiveness.
- **Tuition is not comparable across currencies**, and the fee basis (annual / per credit / programme total) is not recorded consistently. Currency-specific medians are reported side by side and never converted: USD 77,579 (n=32) · HKD 369,000 (n=23) · GBP 37,000 (n=21) · SGD 65,749 (n=14) · EUR 23,290 (n=12) · AUD 53,400 (n=10).
- **The frame is purposive, not representative.** QS Top 100-oriented sampling with uneven regional depth; no claim about all BA/DS programmes is warranted.
- **`year` mixes 2026 (130) and 2027 (22) labels**, read as intake years. Confirm before any year-on-year comparison.
- **Free-text fields remain un-harmonised** (`english_requirement`, `minimum_gpa`, `application_fee`, deadlines). Treat them as recorded evidence, not categories.
- **`duplicate_programme_id` is an audit flag from the 155-row file**, not a property of the 152-row table: 11 rows still carry it while only 8 belong to genuinely repeated programmes. The shortlist uses it to avoid listing one programme twice, which also removes three programmes that became unique after de-duplication. Removing that rule would admit NUS MSc Business Analytics to the eligibility pool; the published shortlist keeps the submitted rule.

## AI use

An AI assistant supported official-site review, evidence extraction, coding drafts, validation execution, disagreement tabulation, shortlist reconciliation and report production. Member C reviewed staged outputs and acted as final integrator. Human coders produced the two independent coding files that the kappa figures come from; no inter-coder statistic was invented. See the AI-use log in the report for the same disclosure.

## License

Code and notebooks: [MIT](LICENSE). Dataset and documentation: [CC BY 4.0](LICENSE-DATA).
