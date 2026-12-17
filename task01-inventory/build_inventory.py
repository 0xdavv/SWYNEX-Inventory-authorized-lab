#!/usr/bin/env python3
"""Asset inventory builder for Swynex Task 01 (fictional practice lab).

Reads alert data, checks every row against the documented rules, and writes:
  inventory.csv     one row per registered lab asset
  rejects.csv       rows that failed a check, with the reason
  run-summary.json  counts for this run

Nothing is silently fixed. A bad row is rejected and listed, never repaired.

Exit codes: 0 ok, 2 file not found, 3 empty input / no data rows, 4 wrong header.
"""
import argparse
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent

REQUIRED_FIELDS = ["alert_id", "timestamp", "asset", "event", "severity", "source"]

# Allowed values. The data dictionary does not list these, so they are an
# assumption taken from the values seen in practice-data.csv (see README).
ALLOWED = {
    "severity": {"low", "medium", "high"},
    "event": {"health_check", "policy_denied", "login_failed"},
    "source": {"lab-endpoint", "lab-gateway", "lab-service"},
}
ALERT_ID_RE = re.compile(r"^ALERT-\d{4}$")
TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")

INV_COLS = [
    "asset_id", "hostname", "role", "owner_name", "owner_role", "criticality",
    "location", "alert_count", "high", "medium", "low", "event_types_seen",
    "sources_seen", "first_seen", "last_seen", "high_alert_ids", "data_label",
]
OUTPUT_FILES = ["inventory.csv", "rejects.csv", "run-summary.json"]


def fail(code, msg):
    print(f"ERROR: {msg}")
    sys.exit(code)


def load_register(path):
    if not path.is_file():
        fail(2, f"lab register not found: {path}")
    with path.open(newline="", encoding="utf-8-sig") as f:
        return {r["asset_id"]: r for r in csv.DictReader(f)}


def valid_timestamp(value):
    if not TS_RE.match(value):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return True


def check_row(row, seen_ids, register):
    """Return a list of reasons this row is bad. Empty list means it is fine."""
    if None in row or any(v is None for v in row.values()):
        return ["wrong number of columns"]
    reasons = []

    alert_id = row["alert_id"].strip()
    if not alert_id:
        reasons.append("blank alert_id")
    elif not ALERT_ID_RE.match(alert_id):
        reasons.append(f"alert_id '{alert_id}' not in ALERT-0000 format")
    elif alert_id in seen_ids:
        reasons.append(f"duplicate alert_id '{alert_id}'")

    ts = row["timestamp"].strip()
    if not ts:
        reasons.append("blank timestamp")
    elif not valid_timestamp(ts):
        reasons.append(f"timestamp '{ts}' is not valid UTC ISO 8601 (YYYY-MM-DDTHH:MM:SSZ)")

    asset = row["asset"].strip()
    if not asset:
        reasons.append("blank asset")
    elif asset not in register:
        reasons.append(f"asset '{asset}' not in lab register")

    for field in ("event", "severity", "source"):
        value = row[field].strip()
        if not value:
            reasons.append(f"blank {field}")
        elif value not in ALLOWED[field]:
            reasons.append(f"{field} '{value}' not in allowed list")
    return reasons


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--input", default=str(HERE / "input" / "practice-data.csv"))
    ap.add_argument("--register", default=str(HERE / "input" / "lab-register.csv"))
    ap.add_argument("--outdir", default=str(HERE / "output"))
    args = ap.parse_args()

    input_path, register_path, outdir = Path(args.input), Path(args.register), Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    for name in OUTPUT_FILES:  # remove stale results so an old run is never mistaken for this one
        (outdir / name).unlink(missing_ok=True)

    register = load_register(register_path)
    if not input_path.is_file():
        fail(2, f"input file not found: {input_path}")

    with input_path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            fail(3, "input file is empty (no header row). No inventory written.")
        if reader.fieldnames != REQUIRED_FIELDS:
            fail(4, f"header is {reader.fieldnames}, expected {REQUIRED_FIELDS}. No inventory written.")
        rows = [(reader.line_num, r) for r in reader]
    if not rows:
        fail(3, "input has a header but no data rows. No inventory written, because an "
                "all-zero inventory could be mistaken for 'no alerts happened'.")

    stats = {
        a: {"n": 0, "high": 0, "medium": 0, "low": 0, "events": set(), "sources": set(),
            "first": None, "last": None, "high_ids": []}
        for a in register
    }
    rejected, seen_ids = [], set()
    accepted = 0
    for line_no, row in rows:
        reasons = check_row(row, seen_ids, register)
        if row.get("alert_id"):
            seen_ids.add(row["alert_id"].strip())
        if reasons:
            vals = [v if v is not None else "" for k, v in row.items() if k is not None]
            rejected.append({"line_number": line_no, "alert_id": (row.get("alert_id") or "").strip(),
                             "asset": (row.get("asset") or "").strip(),
                             "reason": "; ".join(reasons), "raw_row": "|".join(vals)})
            continue
        accepted += 1
        s = stats[row["asset"].strip()]
        s["n"] += 1
        s[row["severity"].strip()] += 1
        s["events"].add(row["event"].strip())
        s["sources"].add(row["source"].strip())
        ts = row["timestamp"].strip()
        s["first"] = ts if s["first"] is None or ts < s["first"] else s["first"]
        s["last"] = ts if s["last"] is None or ts > s["last"] else s["last"]
        if row["severity"].strip() == "high":
            s["high_ids"].append(row["alert_id"].strip())

    with (outdir / "inventory.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=INV_COLS, lineterminator="\n")
        w.writeheader()
        for asset_id, reg in register.items():
            s = stats[asset_id]
            w.writerow({
                "asset_id": asset_id, "hostname": reg["hostname"], "role": reg["role"],
                "owner_name": reg["owner_name"], "owner_role": reg["owner_role"],
                "criticality": reg["criticality"], "location": reg["location"],
                "alert_count": s["n"], "high": s["high"], "medium": s["medium"], "low": s["low"],
                "event_types_seen": ";".join(sorted(s["events"])),
                "sources_seen": ";".join(sorted(s["sources"])),
                "first_seen": s["first"] or "", "last_seen": s["last"] or "",
                "high_alert_ids": ";".join(s["high_ids"]), "data_label": reg["data_label"],
            })

    with (outdir / "rejects.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["line_number", "alert_id", "asset", "reason", "raw_row"],
                           lineterminator="\n")
        w.writeheader()
        w.writerows(rejected)

    summary = {
        "input_file": str(input_path), "rows_read": len(rows), "accepted": accepted,
        "rejected": len(rejected),
        "asset_alert_counts": {a: stats[a]["n"] for a in register},
        "rejected_rows": [{"line": r["line_number"], "alert_id": r["alert_id"], "reason": r["reason"]}
                          for r in rejected],
    }
    (outdir / "run-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(f"Input file : {input_path.name}")
    print(f"Rows read  : {len(rows)}")
    print(f"Accepted   : {accepted}")
    print(f"Rejected   : {len(rejected)}")
    print("Alerts per registered asset:")
    for a in register:
        s = stats[a]
        print(f"  {a}: {s['n']} (high {s['high']}, medium {s['medium']}, low {s['low']})")
    for r in rejected:
        print(f"REJECTED line {r['line_number']} {r['alert_id']}: {r['reason']}")
    print(f"Wrote {outdir / 'inventory.csv'}")


if __name__ == "__main__":
    main()
