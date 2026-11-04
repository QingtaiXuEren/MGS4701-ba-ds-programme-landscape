# Data dictionary

Field definitions for `data/clean/pilot_data_clean.csv`, the canonical 152-record analysis table. Missing counts are measured on that file.

## At a glance

| Property | Value |
|---|---|
| Total records | **152** |
| Distinct programme_id | **148** |
| Programmes with two intake-year rows | **4** (8 rows) |
| Regions | Europe 50 · Asia 45 · North America 41 · Oceania 16 |
| Intake-year labels | 2026 130 · 2027 22 |

**Blank cells mean _not reported_, never _not required_**. This distinction is central: GRE/GMAT policy is blank for 90 of 152 records, and treating those as permissive would invert the substantive finding.

## Fields

| Field | Type | Missing (of 152) | Definition |
|---|---|---:|---|
| `programme_id` | str | 0 | Team-assigned identifier. 148 unique values across 152 rows; four programmes appear once per intake year. |
| `university` | str | 0 | Official institution name as printed on the source page. |
| `programme_name` | str | 0 | Official award title for the relevant intake. |
| `year` | int64 | 0 | Intake-year label recorded during collection (2026 or 2027). Read as intake year; confirm before year-on-year comparison. |
| `country` | str | 0 | Country or territory of the institution. |
| `region` | str | 0 | Analysis region: North America, Europe, Asia, Oceania. Corrected from `country` where the collected label contradicted it. |
| `school_type` | str | 22 | Public / Private / Other-Unclear. Blank where the source did not establish it. |
| `college_type` | str | 0 | Business School / Engineering-CS / Science-Statistics / Interdisciplinary-Other, following the hosting unit. |
| `ranking_tier` | str | 22 | Team-defined QS-oriented tier (Top / Middle / Other-Unclear). Not a live ranking value. |
| `statistics_core` | str | 45 | 1 = statistics appears in the required/core curriculum, 0 = checked and absent, blank = not codable. Electives never counted. |
| `programming_core` | str | 53 | 1 = programming appears in the required/core curriculum, 0 = checked and absent, blank = not codable. |
| `machine_learning_core` | str | 35 | 1 = machine learning appears in the required/core curriculum, 0 = checked and absent, blank = not codable. |
| `data_visualization_core` | str | 51 | 1 = data visualisation appears in the required/core curriculum, 0 = checked and absent, blank = not codable. |
| `business_analytics_core` | str | 34 | 1 = business analytics appears in the required/core curriculum, 0 = checked and absent, blank = not codable. |
| `core_category_count` | str | 24 | Number of the five core flags coded 1. Blank when no category was codable. |
| `prerequisites` | str | 46 | Recorded prerequisite statement, reduced to Required / Recommended / Not required / Not reported with any detail retained. Blank = not reported. |
| `GRE_GMAT_policy` | str | 90 | Required / Optional / Not required / Waived-Conditional / Recommended / Not reported. Conditional waivers are kept separate from 'not required'. |
| `tuition_amount` | str | 31 | Numeric published amount in the stated currency. Blank = unreported. No exchange conversion; fee basis (annual / per credit / programme total) is not recorded consistently. |
| `currency` | str | 23 | ISO code of the published amount (USD, HKD, GBP, SGD, AUD, EUR, CHF, SEK, CAD, NZD). |
| `duration_months` | str | 9 | Normal full-time duration in months, converted from years where stated. Blank = unreported. |
| `outcomes_reported` | str | 72 | 1 = official employment/career outcomes published, 0 = official sources checked and none published, blank = unknown or not coded. |
| `source_type` | str | 0 | Official Website / Official PDF / UCAS institution-supplied listing / Other. |
| `source_url` | str | 10 | Exact page used to support the row. Blank for a small number of records where the link was not retained. |
| `access_date` | str | 0 | Date the source was read (26 September - 31 October 2026). One date is recorded with slashes. |
| `english_requirement` | str | 32 | Free text as recorded on the official page (test names, score bands). Not harmonised into categories. |
| `work_experience_required` | str | 80 | Free text reduced to Required / Recommended / Not required / Conditional / Not reported, with qualifying detail retained. |
| `application_fee` | str | 82 | Free text as recorded; currency and amount not standardised. |
| `minimum_gpa` | str | 55 | Free text as recorded; scales and equivalency statements vary by institution. |
| `non_business_background_accepted` | str | 19 | Free text recording whether non-business applicants are eligible (Yes / No / conditional wording / Not reported). |
| `study_mode` | str | 5 | Full-time, part-time or mixed delivery as stated. |
| `application_deadline` | str | 62 | Deadline text as recorded; may list several rounds and mixed date formats. |
| `record_number` | int64 | 0 | Original position in the 155-row workbook. Joins to `dedup_log.csv`. |
| `region_source` | str | 0 | Region label exactly as collected, before the country-based correction. |
| `region_corrected_by_country` | bool | 0 | True when `region` was changed because `country` contradicted the collected label. |
| `tuition_amount_raw` | str | 31 | Tuition exactly as written in the source sheet, before numeric parsing. |
| `duration_months_raw` | str | 9 | Duration exactly as written in the source sheet, before conversion. |
| `duplicate_programme_id` | bool | 0 | Audit flag computed on the 155-row raw file: True when the programme_id appears more than once there. After de-duplication 11 rows still carry it, but only four programmes (8 rows) genuinely have two intake-year rows. Used in the shortlist rule to avoid listing one programme twice. |
| `duplicate_university_programme_title` | bool | 0 | Audit flag computed on the 155-row raw file: True when university + programme title repeat exactly, which is how the same-year duplicates were detected. Retained for traceability, not as a statement about the 152-row file. |
| `dedup_status` | str | 0 | kept or dropped in the 155 to 152 transition. |
| `dedup_reason` | str | 152 | Verbatim reason for a dropped record; blank on kept rows. |

## Coding categories used in validation

Two fields were independently hand-coded and validated; their category sets are fixed in `docs/gold_set_codebook.csv`.

| Field | Allowed labels |
|---|---|
| `test_policy` | Required · Optional · Not required · Waived-Conditional · Recommended · Not reported |
| `prerequisite_status` | Required · Recommended · Not required · Not reported |

`Not reported` is retained as a category when computing agreement, because a shared absence of evidence is itself a coding outcome; the validation notebook also reports kappa on substantive labels only.

## Related files

| File | Contents |
|---|---|
| `data/raw/pilot_data_raw.csv` | 155 records exactly as collected, before harmonisation. |
| `data/reference/frozen_152/*.csv` | Frozen outputs the cleaning notebook asserts row-by-row against. |
| `data/clean/dedup_log.csv` | The three removed records and the evidence for each removal. |
| `data/clean/pilot_data_clean_all155.csv` | Pre-deduplication table, kept for audit. |
| `data/clean/cleaning_audit.csv` | Per-field missing counts and dtypes from the cleaning run. |
| `data/validation/gold_set.csv` | Final adjudicated gold set (152 items). |
| `data/validation/intercoder_agreement.csv` | Cohen's kappa on the 40 double-coded items. |
| `data/validation/recorded_vs_human_agreement.csv` | Recorded-label agreement, not extraction accuracy. |
| `data/validation/coder_disagreements.csv` | Every label disagreement and its resolution trail. |
| `data/validation/adjudication_log.csv` | Decisions, rationale and evidence per disputed item-field. |
| `data/analysis/rq2_shortlist_top10.csv` | Reconciled shortlist reproduced by `14_analysis.ipynb`. |

## Known limitations of these fields

- Tuition mixes annual, per-credit and programme-total figures and is never converted; compare only within a currency.
- Free-text admission fields (`english_requirement`, `minimum_gpa`, `application_fee`, `application_deadline`) are recorded evidence, not harmonised categories.
- Curriculum flags describe the required/core curriculum only; elective-heavy programmes may look thinner than they are.
- Only `test_policy` and `prerequisite_status` were human-validated; other fields carry no reliability estimate.
