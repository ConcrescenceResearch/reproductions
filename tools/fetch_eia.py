"""Download the EIA-860M workbooks listed in battery/sources.json and check each SHA-256. Needs curl."""
import hashlib, json, subprocess, sys
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "battery"
(root / "data").mkdir(exist_ok=True)
bad = 0
for s in json.loads((root / "sources.json").read_text(encoding="utf-8")):
    target = root / "data" / s["file"]
    for url in (s["url"], s.get("fallback_url")):
        if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == s["sha256"]:
            break
        if url:
            done = subprocess.run(["curl", "-sSfL", "--max-time", "120", "-o", str(target), url])
            if done.returncode:
                print(s["file"], url, "not downloaded")
    ok = target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == s["sha256"]
    bad += not ok
    print(s["file"], "ok" if ok else "MISSING OR DIFFERENT: download it from the EIA-860M page and compare the hash")
sys.exit(1 if bad else 0)
