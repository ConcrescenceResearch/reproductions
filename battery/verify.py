"""Verify the released tables against archived unit rows and frozen inputs."""

import csv
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
from math import isclose


ROOT = Path(__file__).resolve().parent


def read_panel(relative_path):
    with (ROOT / relative_path).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def ordinal(value):
    year, month = map(int, value.split("-"))
    return 12 * year + month


def check(rows):
    keys = {(row["cohort_year"], row["plant_id"], row["generator_id"]) for row in rows}
    assert len(keys) == len(rows), "Duplicate cohort identity"
    total, by_month, by_three = Decimal(0), Decimal(0), Decimal(0)
    for row in rows:
        scheduled = ordinal(row["planned_month"])
        endpoint = ordinal(row["endpoint"])
        assert endpoint >= scheduled + 3, row
        weight = Decimal(row["mw"])
        assert weight.is_finite() and weight > 0, row
        total += weight
        if row["observed_operating_month"]:
            operating = ordinal(row["observed_operating_month"])
            assert operating <= endpoint and row["outcome_source"] in {"Operating", "Retired"}, row
            by_month += weight if operating <= scheduled else 0
            by_three += weight if operating <= scheduled + 3 else 0
            expected = operating <= scheduled + 3
        else:
            expected = False
        assert int(row["confirmed_by_3m"]) == expected, row
    return total, by_month / total, by_three / total


def check_summary(rows, stats):
    total, by_month, by_three = check(rows)
    assert stats["units"] == len(rows)
    assert isclose(float(total), stats["mw"])
    assert isclose(float(by_month), stats["onTime"])
    assert isclose(float(by_three), stats["within3"])


if __name__ == "__main__":
    figures = json.loads((ROOT / "outputs/report-figures.json").read_text(encoding="utf-8"))
    original = read_panel("outputs/panel.csv")
    fixed = read_panel("outputs/fixed/panel.csv")
    check_summary([row for row in original if row["cohort_year"] != "2026"], figures["total"])
    for index, year in enumerate(map(str, range(2023, 2027))):
        check_summary([row for row in original if row["cohort_year"] == year], figures["years"][index])
        same_year = [row for row in fixed if row["cohort_year"] == year]
        assert all(row["endpoint"] == f"{year}-10" for row in same_year)
        check_summary(same_year, figures["janJul"][index])
    for entry in json.loads((ROOT / "sources.json").read_text(encoding="utf-8")):
        workbook = ROOT / "data" / entry["file"]
        if workbook.exists():
            assert sha256(workbook.read_bytes()).hexdigest() == entry["sha256"], workbook
    assert Decimal(100_000_000) * Decimal("0.08") * Decimal(3) / 12 == 2_000_000
    print(f"Verified {len(original)} primary rows, {len(fixed)} same-year rows, and the published carry example.")
