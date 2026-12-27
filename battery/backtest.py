"""Compare historical schedule benchmarks using only matured earlier vintages."""

import csv
import json
from collections import defaultdict
from pathlib import Path
import sys


def group(row, model):
    month = int(row["planned_month"][-2:])
    quarter = (month - 1) // 3 + 1
    stage = row["stage"] if row["stage"] in {"U", "V", "TS"} else "other"
    if model == "quarter":
        return (quarter,)
    if model == "stage":
        return (quarter, stage)
    return (quarter, stage, month == 12)


def fit(rows, model, prior):
    counts = defaultdict(lambda: [0, 0])
    for row in rows:
        bucket = counts[group(row, model)]
        bucket[0] += int(row["confirmed_by_3m"])
        bucket[1] += 1
    return {key: (success + 20 * prior) / (count + 20) for key, (success, count) in counts.items()}


def score(rows, estimator):
    scored = [(estimator(row), int(row["confirmed_by_3m"]), float(row["mw"])) for row in rows]
    return {
        "brier_units": sum((p - actual) ** 2 for p, actual, _ in scored) / len(scored),
        "brier_mw": sum(mw * (p - actual) ** 2 for p, actual, mw in scored) / sum(mw for _, _, mw in scored),
        "predicted_unit_share": sum(p for p, _, _ in scored) / len(scored),
    }


def test_year(rows, year, through_month):
    test = [row for row in rows if int(row["cohort_year"]) == year and int(row["planned_month"][-2:]) <= through_month]
    excluded_plants = {row["plant_id"] for row in test}
    train = [row for row in rows if int(row["cohort_year"]) <= year - 2 and row["plant_id"] not in excluded_plants
             and int(row["planned_month"][-2:]) <= through_month]
    assert train and test
    prior = sum(int(row["confirmed_by_3m"]) for row in train) / len(train)
    models = {"pooled": score(test, lambda row: prior)}
    for model in ("quarter", "stage", "stage_december"):
        fitted = fit(train, model, prior)
        models[model] = score(test, lambda row: fitted.get(group(row, model), prior))
    return {
        "year": year, "through_month": through_month, "train_rows": len(train), "test_rows": len(test),
        "train_years": sorted({int(row["cohort_year"]) for row in train}),
        "test_mw": sum(float(row["mw"]) for row in test),
        "observed_unit_share": sum(int(row["confirmed_by_3m"]) for row in test) / len(test),
        "models": models,
    }


if __name__ == "__main__":
    input_path, fixed_path, output_path = map(Path, sys.argv[1:])

    def read(path):
        with path.open(newline="", encoding="utf-8-sig") as source:
            return list(csv.DictReader(source))

    panel = read(input_path)
    fixed = read(fixed_path)
    results = [test_year(panel, 2025, 12), test_year(fixed, 2025, 7), test_year(fixed, 2026, 7)]
    output_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
