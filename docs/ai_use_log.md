# AI use log

This log records how AI assistance was used, so a reader can judge which outputs depend on it. The
central consequence: both coder files contain AI-assisted work, so the reported kappa values measure
agreement between two coder **submissions**, not between two unaided humans.

## Tools used

- GitHub Copilot / OpenAI Codex: coding assistance, evidence extraction support, text drafting.
- The DOCX report is generated from the repository's own data files by `scripts/build_final_report.py`,
  so every number in the report traces to a CSV or JSON file.

## Where AI assistance was used

| Stage | AI involvement | Human check |
|---|---|---|
| Sampling frame | Suggested institutions; searched official programme pages | Members confirmed each programme and URL |
| Evidence extraction | Located candidate sentences for prerequisites, test policy, tuition, deadlines | Members reviewed each extraction before it entered the workbook |
| Record drafting | Drafted 18 gap-filling records from official pages | Member review before merge |
| Coding | Drafted label assignments and evidence quotes for both coder sheets | Coders reviewed their own sheets; both files therefore contain AI-assisted work |
| Validation | Implemented agreement, Cohen's kappa, coverage checks and disagreement tables | Re-computed from completed files by `13_validation_executed.ipynb` |
| Adjudication | Logged disagreements; proposed resolutions | Final decisions with reasons in `data/validation/adjudication_log.csv` |
| Decomposition / portfolio | Implemented the Kitagawa decomposition and the enumeration solver | Methods, weights and limits reviewed |
| Documentation | Drafted README, data dictionary and report prose | Member review and final integration |

## What AI assistance was not used for

- No kappa value, agreement percentage or disagreement count was invented; all come from the executed
  notebook and the coder files.
- Recorded labels were not altered to raise agreement; agreement is reported **before** adjudication.
- No source URL was fabricated. Where a link was not retained the cell is blank, and
  `docs/member_C_source_check_30.xlsx` records a 30-link audit.
- Missing values were never filled with plausible substitutes; a blank means "not reported".

## Consequence for the validation section

Reported values (kappa = 0.301 for test policy, 0.299 for prerequisites, Not reported included) measure
agreement between coder submissions. A stricter design would require blind, unaided human coding; that
is the main methodological limitation of the validation and is stated in the report.

## Reproducibility

All AI-assisted artefacts are in the repository: notebooks `12`-`16`, the scripts in `scripts/`, the
coder files, the adjudication log and the source audit. `python scripts/check_integrity.py` re-asserts
record counts, kappa values and the presence of every figure and shortlist row.