"""Fail if the repository holds a credential, a private path, a personal contact or name pattern, or a paid-data file."""
import re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES = {
    "credential": r"sk_(live|test)_\w{8}|rk_live_\w{8}|whsec_\w{8}|ghp_\w{20}|hf_\w{20}|re_[A-Za-z0-9]{20}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|conc_[A-Za-z0-9_-]{40}",
    "private path": r"[A-Za-z]:\\+Users\\|/Users/[a-z]|/home/[a-z]|\.codex|concrescence-keys|dist-private",
    "email": r"[A-Za-z0-9._%+-]+@(?!concrescence\.si|example\.)[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    "orcid": r"orcid\.org|\b\d{4}-\d{4}-\d{4}-\d{3}[\dX]\b",
}
PAID = ("pairs.csv", "generators.csv", "changes.csv", "headline.json")
# Extra words to refuse, such as a personal name, are given at run time so they are never stored here.
for word in sys.argv[1:]:
    RULES[f"word {len(RULES)}"] = re.escape(word)

found, files = [], [p for p in ROOT.rglob("*") if p.is_file() and not {"__pycache__", ".git", "data"} & set(p.parts)]
for path in files:
    name = path.relative_to(ROOT).as_posix()
    if path.name in PAID:
        found.append((name, "paid data file name"))
    if path == Path(__file__).resolve():
        continue
    text = path.read_text(encoding="utf-8", errors="replace")
    for rule, pattern in RULES.items():
        for m in re.finditer(pattern, text, re.IGNORECASE):
            found.append((name, f"{rule}: {m.group(0)[:40]}"))
for item in found:
    print(*item, sep=": ")
print(f"scanned {len(files)} files: {len(found)} findings")
sys.exit(1 if found else 0)
