# U.S. battery project delivery evidence

Concrescence froze the January EIA-860M Planned sheets for 2023–26 and computed two outcomes: reported operation by the due month and by the end of the third calendar month afterward. The primary release is dated December 19, 2026. EIA preliminary records can be revised and the analysis uses the exact input hashes listed in `sources.json`.

## Reproduce

Use Python 3.11 or newer. Install `openpyxl==3.1.5` and save the eight workbooks in a `data` directory alongside this file, using the filenames in `sources.json`. The manifest gives the workbook and fallback links. EIA sometimes restricts automated requests, so a browser download from the inventory archive can be required. Compare SHA-256 hashes before rerunning.

```text
python analysis.py
python analysis.py --fixed
python backtest.py outputs/panel.csv outputs/fixed/panel.csv outputs/backtest.json
python publish_figures.py outputs/panel.csv outputs/fixed/panel.csv outputs/backtest.json outputs/report-figures.json
python verify.py
```

`verify.py` can also check the distributed rows and report tables without downloading any workbooks. `outputs/panel.csv` preserves the frozen January MW, dates and status and the matched follow-up sheet. `outputs/fixed/panel.csv` restricts every cohort to January–July due dates and uses the same reporting endpoint, October of the cohort year. `outputs/summary.json` records category counts and input hashes. `outputs/backtest.json` has the test vintages, sample sizes, unit- and MW-weighted Brier scores, and average predicted unit rates.

## Interpret the fields

The unit is a plant code and generator ID in one January workbook. A project can have several generator IDs, and an unfinished unit can recur across January vintages. The pooled MW sum counts originally planned MW across schedules. EIA reports operation in calendar months. `on_time_90` is the code for confirmed operation by the end of the third calendar month after the due month. `confirmed_by_3m` is the binary confirmation target. Its zero value also covers observations without a verified start by the deadline. `late_status` distinguishes verified later starts, still-planned records, canceled-or-postponed records and unresolved records. The plant-level co-location flag is a proxy from the same workbook and cannot establish the physical configuration.

The Brier score is the mean squared difference between the probability assigned and the binary outcome. Quarter, stage and quarter-plus-stage-plus-December buckets are exploratory. The fitting uses historical unit frequencies with 20 pooled unit-equivalents of shrinkage per cell. Held-out plants are removed from training, December can only be evaluated in the full-year test, and the July tests use the matched follow-up window. The results do not establish a universal delay rate for all proposals or a reason for any specific delay.

## Financial example

Simple incremental carry is average drawn balance × annual interest rate × delay months ÷ 12. A $100 million average balance at 8% implies $2 million of incremental carry for three months. Project-specific costs depend on draw schedules, pricing, fees, bridges, deferred operating cash flows, and contract terms. The historical schedule shares are not inputs to a project-level valuation or estimates of actual costs.
