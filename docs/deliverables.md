# Deliverables map

Where each required submission element lives, and how it can be checked.

| Requirement | File(s) | How to verify |
|---|---|---|
| Raw dataset | `data/raw/pilot_data_raw.csv` | 155 rows, 31 columns, as collected |
| Cleaned dataset | `data/clean/pilot_data_clean.csv` | 152 rows, 148 programme IDs; regenerated and asserted by `12_cleaning_152.ipynb` |
| De-duplication evidence | `data/clean/dedup_log.csv`, `data/reference/frozen_152/` | Three removed records with reasons; notebook asserts row-by-row equality with the frozen copies |
| Hand-coded gold set (≥150 items) | `data/validation/gold_set.csv` | 152 items; `validation_status.json` records `gold_set_items: 152`, `minimum_gold_items_met: true` |
| Codebook used to code it | `docs/gold_set_codebook.csv`, `data/validation/gold_set_codebook.csv` | Label sets and operational rules per field |
| Coder brief | `docs/coding_instructions.md` | Instructions issued with the blind packets |
| Blind packets | `data/validation/coder_A_blind_152.csv`, `coder_B_blind_152.csv`, `overlap_40.csv` | Labels omitted; packet order differs per coder |
| Completed coding files | `data/validation/coder_A_152_completed.csv`, `coder_B_152_completed.csv`, `overlap_A_completed.csv`, `overlap_B_completed.csv` | Full coverage: 152 / 152 / 40 / 40 |
| Collection, cleaning, extraction code | `notebooks/12_cleaning_152.ipynb`, `13_validation_executed.ipynb`, `14_analysis.ipynb` | Runnable end to end; outputs regenerated in this repository |
| Validation notebook producing the reported agreement figures | `notebooks/13_validation_executed.ipynb` | Recomputes κ and agreement from the completed coder files; matches the report's Validation section |
| Validation figures | `data/validation/intercoder_agreement.csv`, `recorded_vs_human_agreement.csv`, `coding_coverage.csv` | Written by the validation notebook |
| Disagreement analysis | `data/validation/coder_disagreements.csv`, `within_coder_disagreements.csv`, `adjudication_log.csv` | 35 inter-coder disagreements, 7 within-coder conflicts, 0 unresolved |
| Data documentation | `README.md`, `docs/data_dictionary.md` | Source, collection dates, record counts, field definitions, known gaps and biases |
| Findings and figures | `report/15_final_group_report.pdf`, `figures/*.png` | Four findings, each with a figure produced by `14_analysis.ipynb` |
| RQ2 shortlist | `data/analysis/rq2_shortlist_top10.csv`, `data/analysis/rq2_eligibility_pool.csv` | Ten programmes; reproduced by `14_analysis.ipynb` |
| Source audit | `docs/member_C_source_check_30.xlsx` | 30 official links checked with evidence |
| Consolidated validation workbook | `docs/validation_results_and_gold_set.xlsx` | Agreement summary, disagreement tables, adjudication log, gold set |
| Report source | `report/15_final_group_report.docx` | Editable version of the PDF |

## Figures produced by `14_analysis.ipynb`

| Figure | File | Shows |
|---|---|---|
| 1 | `figures/01_records_by_region.png` | Records per region |
| 2 | `figures/02_core_curriculum_by_region.png` | Required/core curriculum prevalence by region |
| 3 | `figures/03_duration_by_region.png` | Programme duration distribution |
| 4 | `figures/04_test_policy_by_region.png` | GRE/GMAT policy recorded by region |
| 5 | `figures/05_tuition_median_by_currency.png` | Median tuition within each currency |
| 6 | `figures/06_outcomes_reporting_by_region.png` | Public-outcome reporting status by region |
| 7 | `figures/07_core_curriculum_by_college.png` | Core curriculum by college type |

## Reproducing the numbers

```bash
pip install -r requirements.txt
jupyter lab          # run 12 → 13 → 14 in order
python scripts/make_data_dictionary.py   # optional: refresh the field table
```

`12_cleaning_152.ipynb` reports `raw_records: 155`, `analysis_records: 152`, `removed_records: 3`,
`region_corrections: 1`, and `all_rows_and_fields_match` for each frozen reference file.
`13_validation_executed.ipynb` reports κ = 0.301 / 0.299 on the full label set and 0.135 / 0.483 on
substantive labels only. Those are the figures quoted in the report.
