"""Build the report's compact data file from the frozen cohort panel."""

import csv
import json
from pathlib import Path
import sys


def summarize(rows, label):
    mw = sum(float(row["mw"]) for row in rows)
    arrived = [row for row in rows if row["confirmed_by_3m"] == "1"]
    absent = [row for row in rows if not row["observed_operating_month"]]
    unmatched = [row for row in absent if row["outcome_source"] not in {"Planned", "Canceled or Postponed"}]
    return {
        "label": label,
        "units": len(rows),
        "mw": mw,
        "onTime": sum(float(row["mw"]) for row in arrived if row["observed_operating_month"] <= row["planned_month"]) / mw,
        "within3": sum(float(row["mw"]) for row in arrived) / mw,
        "unitsWithin3": len(arrived) / len(rows),
        "unresolved": sum(float(row["mw"]) for row in absent) / mw,
        "unmatched": sum(float(row["mw"]) for row in unmatched) / mw,
        "laterStart": sum(float(row["mw"]) for row in rows if row["late_status"] == "operated_late") / mw,
        "stillPlanned": sum(float(row["mw"]) for row in rows if row["late_status"] == "still_planned") / mw,
        "canceledOrPostponed": sum(float(row["mw"]) for row in rows if row["late_status"] == "canceled_or_postponed") / mw,
    }


if __name__ == "__main__":
    panel_path, fixed_path, backtest_path, output_path = map(Path, sys.argv[1:])
    with panel_path.open(newline="", encoding="utf-8-sig") as source:
        rows = list(csv.DictReader(source))
    with fixed_path.open(newline="", encoding="utf-8-sig") as source:
        fixed = list(csv.DictReader(source))
    main = [row for row in rows if row["cohort_year"] != "2026"]
    cohorts = [[row for row in rows if row["cohort_year"] == str(year)] for year in range(2023, 2027)]
    labels = ("2023", "2024", "2025", "2026 Jan–Jul")
    backtest = json.loads(backtest_path.read_text(encoding="utf-8"))
    output = {
        "total": summarize(main, "2023–25"),
        "years": [summarize(cohort, label) for cohort, label in zip(cohorts, labels)],
        "janJul": [summarize([row for row in fixed if row["cohort_year"] == str(year)], str(year)) for year in range(2023, 2027)],
        "stage": [summarize([row for row in main if row["stage"] in stages], label) for label, stages in (
            ("Construction complete", {"TS"}), ("Under construction, over 50%", {"V"}),
            ("Under construction, up to 50%", {"U"}), ("Other reported status", {row["stage"] for row in main} - {"TS", "V", "U"}),
        )],
        "backtest": [
            {"label": f"{row['year']}" + (" Jan–Jul" if row["through_month"] == 7 else ""),
             "scores": [row["models"][model]["brier_mw"] for model in ("pooled", "quarter", "stage", "stage_december")]}
            for row in backtest
        ],
    }
    output_path.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
