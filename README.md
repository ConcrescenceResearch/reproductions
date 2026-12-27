# Concrescence reproductions and clients

Code to check published Concrescence figures against public sources. None of it has had academic peer review.

| Folder | What it reproduces | Needs | Command |
|---|---|---|---|
| `benchmarks/` | CN-UID, indirect bidders' share at Treasury coupon auctions | Python 3.11, network | `python benchmarks/cn_uid.py` |
| `battery/` | U.S. battery projects against their January start dates, 2023 to 2026 | `pip install openpyxl==3.1.5`, eight EIA-860M workbooks | `python tools/fetch_eia.py`, then the commands in `battery/README.md` |
| `power-date/` | The Power Date Ledger, 21 December 2026 | Python 3.11 | `cd power-date && python model.py` |
| `sdk/` | Python and TypeScript clients for the public API | see each folder | |

`python -m unittest discover -s tests` runs offline. `python tools/scan.py` looks for secrets, private paths and paid data.

Sources keep their own terms: U.S. Treasury Fiscal Data and EIA-860M are U.S. government publications.

Licence: MIT for code (`LICENSE`), CC BY 4.0 for tables and text (`LICENSE-DATA.md`).
