#!/usr/bin/env python3
"""Make the synthetic test inputs from the original practice file.
Each file changes exactly one thing. The original is never modified."""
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


write("synthetic_T02_blank_asset.csv", changed("ALERT-0005", "asset", ""))
write("synthetic_T03_bad_severity.csv", changed("ALERT-0011", "severity", "critical"))
write("synthetic_T04_header_only.csv", [])
write("synthetic_T05_unregistered_asset.csv", changed("ALERT-0024", "asset", "LAB-09"))
print("Wrote 4 synthetic files to", DST)
