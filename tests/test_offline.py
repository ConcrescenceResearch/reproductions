"""Offline checks: python -m unittest discover -s tests"""
import subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmarks"))
from cn_uid import compare, compute

ROW = dict(security_type="Note", floating_rate="No", inflation_index_security="No", auction_date="2026-01-08", comp_accepted="200", indirect_bidder_accepted="130")


class Tests(unittest.TestCase):
    def test_share_is_weighted_by_amount_and_excludes_floating_notes(self):
        got = compute([ROW, {**ROW, "comp_accepted": "100", "indirect_bidder_accepted": "20"}, {**ROW, "floating_rate": "Yes"}])
        self.assertEqual(got, {"2026-01": (50.0, 2)})
        self.assertEqual(compare(got, [dict(period="2026-01", value=50.0, n=2, state="final")]), [])
        self.assertEqual(len(compare(got, [dict(period="2026-01", value=51.0, n=2, state="final")])), 1)

    def test_battery_tables_match_their_rows(self):
        subprocess.run([sys.executable, "verify.py"], cwd=ROOT / "battery", check=True)


if __name__ == "__main__":
    unittest.main()
