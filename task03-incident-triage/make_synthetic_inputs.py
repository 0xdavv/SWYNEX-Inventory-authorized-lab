#!/usr/bin/env python3
"""Make the synthetic test inputs. The original practice file is never modified."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "input" / "practice-data.csv"
DST = HERE / "tests" / "inputs"
DST.mkdir(parents=True, exist_ok=True)

with SRC.open(newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    header = reader.fieldnames
    rows = list(reader)


def write(name, new_rows):
    with (DST / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header, lineterminator="\n")
        w.writeheader()
        w.writerows(new_rows)


def changed(alert_id, field, value):
    out = []
    for r in rows:
        r = dict(r)
        if r["alert_id"] == alert_id:
            r[field] = value
        out.append(r)
    return out


def alert(n, ts):
    return {"alert_id": f"ALERT-{n:04d}", "timestamp": ts, "asset": "LAB-01",
            "event": "health_check", "severity": "low", "source": "lab-endpoint"}


write("synthetic_T02_blank_asset.csv", changed("ALERT-0005", "asset", ""))
write("synthetic_T03_bad_severity.csv", changed("ALERT-0011", "severity", "critical"))
write("synthetic_T04_header_only.csv", [])
# Two candidates with identical scores. The later window is listed first and has the lower ID,
# so neither file order nor ID order can produce the expected result by accident.
write("synthetic_T05_tied_scores.csv", [alert(1, "2026-01-01T13:00:00Z"), alert(2, "2026-01-01T09:00:00Z")])
write("synthetic_T06_reversed_order.csv", list(reversed(rows)))
print("Wrote 5 synthetic files to", DST)
