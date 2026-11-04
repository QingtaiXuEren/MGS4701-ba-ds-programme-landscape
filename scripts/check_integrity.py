"""Fast integrity checks for the published dataset.

Run locally with `python scripts/check_integrity.py`, or in CI.
Exits non-zero with a readable message when an expectation breaks.
"""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
failures = []


def check(condition, message):
    if condition:
        print(f"  ok   {message}")
    else:
        print(f"  FAIL {message}")
        failures.append(message)


def load(relative_path):
    path = ROOT / relative_path
    if not path.is_file():
        failures.append(f"missing file: {relative_path}")
        print(f"  FAIL missing file: {relative_path}")
        return None
    return pd.read_csv(path, keep_default_na=False)


print("Raw dataset")
raw = load("data/raw/pilot_data_raw.csv")
if raw is not None:
    check(len(raw) == 155, f"raw rows == 155 (found {len(raw)})")
    check(raw.programme_id.nunique() == 148, f"raw programme IDs == 148 (found {raw.programme_id.nunique()})")

print("Clean dataset")
clean = load("data/clean/pilot_data_clean.csv")
if clean is not None:
    check(len(clean) == 152, f"clean rows == 152 (found {len(clean)})")
    check(clean.programme_id.nunique() == 148, f"clean programme IDs == 148 (found {clean.programme_id.nunique()})")
    check(clean.record_number.is_unique, "record_number is unique")
    numeric_tuition = pd.to_numeric(clean.tuition_amount, errors="coerce")
    check(numeric_tuition.notna().sum() == 121, f"parsed tuition amounts == 121 (found {numeric_tuition.notna().sum()})")
    numeric_duration = pd.to_numeric(clean.duration_months, errors="coerce")
    check(numeric_duration.notna().sum() == 143, f"parsed durations == 143 (found {numeric_duration.notna().sum()})")
    dropped = {20, 21, 58}
    check(not (dropped & set(clean.record_number)), "the three duplicate records are absent")

print("De-duplication log")
dedup = load("data/clean/dedup_log.csv")
if dedup is not None:
    check(len(dedup) == 3, f"dedup log lists 3 removals (found {len(dedup)})")
    check(set(dedup.record_number) == {20, 21, 58}, "dedup log records 20, 21 and 58")

print("Validation")
gold = load("data/validation/gold_set.csv")
if gold is not None:
    check(len(gold) >= 150, f"gold set has at least 150 items (found {len(gold)})")

intercoder = load("data/validation/intercoder_agreement.csv")
if intercoder is not None:
    expected = {
        ("test_policy", "included"): 0.3015,
        ("test_policy", "excluded"): 0.1351,
        ("prerequisite_status", "included"): 0.2990,
        ("prerequisite_status", "excluded"): 0.4834,
    }
    for (field, treatment), target in expected.items():
        row = intercoder[(intercoder.field == field) & (intercoder.nr_treatment == treatment)]
        if row.empty:
            check(False, f"kappa row present for {field}/{treatment}")
            continue
        observed = float(row.iloc[0].cohen_kappa_unweighted)
        check(abs(observed - target) < 0.001, f"kappa {field}/{treatment} ~= {target} (found {observed:.4f})")

coverage = load("data/validation/coding_coverage.csv")
if coverage is not None:
    check(int(coverage.unfinished_n.sum()) == 0, "no unfinished coding cells")

print("Analysis outputs")
shortlist = load("data/analysis/rq2_shortlist_top10.csv")
if shortlist is not None:
    check(len(shortlist) == 10, f"shortlist has 10 rows (found {len(shortlist)})")
    check(shortlist.programme_id.is_unique, "shortlist programme IDs are distinct")
    check(shortlist.source_url.ne("").all(), "every shortlist row has a source URL")
    amounts = pd.to_numeric(shortlist.tuition_amount, errors="coerce")
    check(amounts.notna().all(), "every shortlist row reports a tuition amount")

figures = sorted((ROOT / "figures").glob("*.png"))
check(len(figures) >= 7, f"at least 7 figures exported (found {len(figures)})")

print()
if failures:
    print(f"{len(failures)} check(s) failed.")
    sys.exit(1)
print("All integrity checks passed.")
