"""Recompute CN-UID, indirect bidders' share of competitive awards at nominal Treasury note and bond auctions, by month.

Source: U.S. Treasury Fiscal Data, securities auctions (public, no key). Standard library only.
    python benchmarks/cn_uid.py              fetch and compare with the published values
    python benchmarks/cn_uid.py FILE.json    use a saved copy of the API answer instead
"""
import collections, json, sys, urllib.request
from pathlib import Path

API = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query"
       "?filter=security_type:in:(Note,Bond),auction_date:gte:2009-01-01&sort=auction_date&page[size]=10000")


def compute(rows):
    months = collections.defaultdict(list)
    for r in rows:
        if (r["security_type"] in ("Note", "Bond") and r["floating_rate"] == "No" and r["inflation_index_security"] == "No"
                and r["auction_date"] >= "2009-01" and r["comp_accepted"] not in (None, "null")
                and r["indirect_bidder_accepted"] not in (None, "null")):
            months[r["auction_date"][:7]].append((float(r["indirect_bidder_accepted"]), float(r["comp_accepted"])))
    return {m: (round(100 * sum(i for i, _ in a) / sum(c for _, c in a), 4), len(a)) for m, a in months.items()}


def compare(got, published):
    """Months whose final published value or auction count differs from the recomputed one."""
    return [(o["period"], o["value"], got.get(o["period"])) for o in published
            if o["state"] == "final" and (o["period"] not in got or abs(got[o["period"]][0] - o["value"]) > 0.0051 or got[o["period"]][1] != o["n"])]


if __name__ == "__main__":
    if len(sys.argv) > 1:
        data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    else:
        with urllib.request.urlopen(urllib.request.Request(API, headers={"User-Agent": "reproduction-client/1.0"}), timeout=90) as r:
            data = json.load(r)
    published = json.loads((Path(__file__).parent / "cn-uid-published.json").read_text(encoding="utf-8"))
    final = [o for o in published["observations"] if o["state"] == "final"]
    wrong = compare(compute(data["data"]), published["observations"])
    print(f"CN-UID version {published['version']}: {len(final) - len(wrong)} of {len(final)} published months reproduced")
    for row in wrong[:12]:
        print("differs:", row)
    sys.exit(1 if wrong else 0)
