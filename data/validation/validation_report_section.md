# Validation

Status: COMPLETED.

The design assigns test_policy to coder A and prerequisite_status to coder B for 152 records each, with both fields independently coded on a shared 40-item overlap set. The figures below use actual coded pairs, with unfinished blanks excluded and Not reported retained or excluded as stated.

The current resolved gold set contains 152 items; the minimum of 150 is met. Unresolved item-field decisions: 0.

## Actual coding coverage

| File | Field | Reviewed | Unfinished | Not reported |
|---|---|---:|---:|---:|
| coder_A_152_completed.csv | test_policy | 152 | 0 | 100 |
| coder_B_152_completed.csv | prerequisite_status | 152 | 0 | 54 |
| overlap_A_completed.csv | test_policy | 40 | 0 | 17 |
| overlap_A_completed.csv | prerequisite_status | 40 | 0 | 4 |
| overlap_B_completed.csv | test_policy | 40 | 0 | 28 |
| overlap_B_completed.csv | prerequisite_status | 40 | 0 | 9 |

## Inter coder agreement before adjudication

| Field | NR | Paired n | Matching n | Agreement | Kappa | Kappa status |
|---|---|---:|---:|---:|---:|---|
| test_policy | included | 40 | 21 | 52.5% | 0.301 | defined |
| test_policy | excluded | 12 | 4 | 33.3% | 0.135 | defined |
| prerequisite_status | included | 40 | 24 | 60.0% | 0.299 | defined |
| prerequisite_status | excluded | 28 | 23 | 82.1% | 0.483 | defined |

## Recorded data versus human agreement

These compare existing recorded labels with human references. They are not automated-extraction accuracy figures because field-level machine provenance is not established.

| Field | Reference | NR | Compared n | Matching n | Agreement |
|---|---|---|---:|---:|---:|
| test_policy | primary_independent_coder | included | 152 | 120 | 78.9% |
| test_policy | primary_independent_coder | excluded | 47 | 35 | 74.5% |
| test_policy | resolved_gold_set | included | 152 | 120 | 78.9% |
| test_policy | resolved_gold_set | excluded | 50 | 37 | 74.0% |
| prerequisite_status | primary_independent_coder | included | 152 | 70 | 46.1% |
| prerequisite_status | primary_independent_coder | excluded | 69 | 53 | 76.8% |
| prerequisite_status | resolved_gold_set | included | 152 | 72 | 47.4% |
| prerequisite_status | resolved_gold_set | excluded | 73 | 55 | 75.3% |

## Disagreements and interpretation

Overlap label disagreements: 35; within-coder main/overlap conflicts: 7. Inspect coder_disagreements.csv and within_coder_disagreements.csv. Preserve the original labels, discuss discrepancies under the common codebook, and enter decisions and evidence in adjudication_log.csv. Rerun this notebook after adjudication.

The team must connect actual disagreement patterns to admissions distributions and shortlist decisions before finalising the report. Shared Not reported decisions can reflect unavailable evidence rather than confirmation of the underlying policy. Only these two fields are validated; other attributes remain descriptive. If analytical values change, log the corrections and rerun the affected analysis. Results and denominators must agree with this notebook's outputs.
