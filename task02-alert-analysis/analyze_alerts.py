#!/usr/bin/env python3
"""Alert analysis for Swynex Task 02 (fictional practice lab).

Groups validated alerts by asset and by time window (UTC) and writes:
  alert_analysis.csv      one row per asset per window that had at least one alert
  window_summary.csv      one row per window (empty windows included), all assets together
  asset_window_matrix.csv alert counts, assets down the side, windows across the top
  rejects.csv             rows that failed a check, with the reason
  run-summary.json        counts for this run

Row checks are the same rules as Task 01. Nothing is silently fixed: a bad row is
rejected and listed. The totals are also reconciled against the Task 01 inventory.

Exit codes: 0 ok, 2 file not found, 3 empty input / no data rows, 4 wrong header,
            5 invalid --window-hours.
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent

REQUIRED_FIELDS = ["alert_id", "timestamp", "asset", "event", "severity", "source"]
ALLOWED = {
    "severity": {"low", "medium", "high"},
    "event": {"health_check", "policy_denied", "login_failed"},
    "source": {"lab-endpoint", "lab-gateway", "lab-service"},
}
ALERT_ID_RE = re.compile(r"^ALERT-\d{4}$")
TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
TS_FMT = "%Y-%m-%dT%H:%M:%SZ"
SEV_RANK = {"low": 1, "medium": 2, "high": 3}
VALID_WINDOWS = (1, 2, 3, 4, 6, 8, 12, 24)  # must divide 24 so windows line up with the clock
FLAG_MULTI_HIGH = "HIGH_ON_MULTIPLE_ASSETS"
OUTPUT_FILES = ["alert_analysis.csv", "window_summary.csv", "asset_window_matrix.csv",
                "rejects.csv", "run-summary.json"]


def fail(code, msg):
    print(f"ERROR: {msg}")
    sys.exit(code)


def load_register(path):
    if not path.is_file():
        fail(2, f"lab register not found: {path}")
    with path.open(newline="", encoding="utf-8-sig") as f:
        return {r["asset_id"]: r for r in csv.DictReader(f)}


def parse_ts(value):
    if not TS_RE.match(value):
        return None
    try:
        return datetime.strptime(value, TS_FMT)
    except ValueError:
        return None


def check_row(row, seen_ids, register):
    """Same rules as Task 01. Returns a list of reasons; empty means the row is fine."""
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
    elif parse_ts(ts) is None:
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


def window_start(dt, hours):
    """Floor a time to the start of its window. Window starts sit on the clock (00:00, 04:00, ...).
    The start is inclusive and the end is exclusive, so 12:00:00 belongs to the 12:00 window."""
    return dt.replace(hour=(dt.hour // hours) * hours, minute=0, second=0, microsecond=0)


def fmt(dt):
    return dt.strftime(TS_FMT)


def write_csv(path, header, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--input", default=str(HERE / "input" / "practice-data.csv"))
    ap.add_argument("--register", default=str(HERE / "input" / "baseline" / "lab-register.csv"))
    ap.add_argument("--baseline", default=str(HERE / "input" / "baseline" / "task01-inventory.csv"))
    ap.add_argument("--outdir", default=str(HERE / "output"))
    ap.add_argument("--window-hours", type=int, default=4)
    args = ap.parse_args()

    input_path, register_path = Path(args.input), Path(args.register)
    baseline_path, outdir, hours = Path(args.baseline), Path(args.outdir), args.window_hours
    outdir.mkdir(parents=True, exist_ok=True)
    for name in OUTPUT_FILES:  # remove stale results so an old run is never mistaken for this one
        (outdir / name).unlink(missing_ok=True)

    if hours not in VALID_WINDOWS:
        fail(5, f"--window-hours {hours} is not allowed. Use one of {list(VALID_WINDOWS)} "
                "(it must divide 24 so windows line up with the clock). No output written.")
    register = load_register(register_path)
    if not input_path.is_file():
        fail(2, f"input file not found: {input_path}")

    with input_path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            fail(3, "input file is empty (no header row). No output written.")
        if reader.fieldnames != REQUIRED_FIELDS:
            fail(4, f"header is {reader.fieldnames}, expected {REQUIRED_FIELDS}. No output written.")
        rows = [(reader.line_num, r) for r in reader]
    if not rows:
        fail(3, "input has a header but no data rows. No output written, because an empty "
                "analysis could be mistaken for 'no alerts happened'.")

    groups = defaultdict(list)  # (window start, asset) -> list of alert dicts
    rejected, seen_ids, accepted = [], set(), 0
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
        dt = parse_ts(row["timestamp"].strip())
        groups[(window_start(dt, hours), row["asset"].strip())].append({
            "dt": dt, "alert_id": row["alert_id"].strip(), "event": row["event"].strip(),
            "severity": row["severity"].strip(), "source": row["source"].strip()})

    # --- alert_analysis.csv: one row per (window, asset) that had alerts ---
    analysis_rows, asset_totals = [], Counter()
    for (ws, asset) in sorted(groups):
        items = sorted(groups[(ws, asset)], key=lambda a: (a["dt"], a["alert_id"]))
        sev = Counter(a["severity"] for a in items)
        ev = Counter(a["event"] for a in items)
        reg = register[asset]
        asset_totals[asset] += len(items)
        analysis_rows.append([
            fmt(ws), fmt(ws + timedelta(hours=hours)), asset, reg["hostname"], reg["owner_name"],
            reg["criticality"], len(items), sev["high"], sev["medium"], sev["low"],
            max((a["severity"] for a in items), key=SEV_RANK.get),
            ";".join(f"{k}:{ev[k]}" for k in sorted(ev)),
            ";".join(sorted({a["source"] for a in items})),
            ";".join(a["alert_id"] for a in items), reg["data_label"]])
    write_csv(outdir / "alert_analysis.csv",
              ["window_start", "window_end", "asset_id", "hostname", "owner_name", "criticality",
               "alert_count", "high", "medium", "low", "highest_severity", "event_counts",
               "sources_seen", "alert_ids", "data_label"], analysis_rows)

    # --- window list: every window from first to last, so quiet windows are not hidden ---
    window_list = []
    if groups:
        cur, last = min(k[0] for k in groups), max(k[0] for k in groups)
        while cur <= last:
            window_list.append(cur)
            cur += timedelta(hours=hours)

    # --- window_summary.csv: all assets together ---
    summary_rows = []
    for ws in window_list:
        cells = [(a, groups[(ws, a)]) for a in register if (ws, a) in groups]
        sev = Counter(x["severity"] for _, items in cells for x in items)
        n = sum(len(items) for _, items in cells)
        with_high = sum(1 for _, items in cells if any(x["severity"] == "high" for x in items))
        summary_rows.append([fmt(ws), fmt(ws + timedelta(hours=hours)), n, len(cells),
                             sev["high"], sev["medium"], sev["low"], with_high,
                             FLAG_MULTI_HIGH if with_high >= 2 else ""])
    write_csv(outdir / "window_summary.csv",
              ["window_start", "window_end", "alert_count", "assets_active", "high", "medium", "low",
               "assets_with_high", "flag"], summary_rows)

    # --- asset_window_matrix.csv ---
    write_csv(outdir / "asset_window_matrix.csv", ["asset_id"] + [fmt(w) for w in window_list],
              [[a] + [len(groups.get((w, a), [])) for w in window_list] for a in register])

    write_csv(outdir / "rejects.csv", ["line_number", "alert_id", "asset", "reason", "raw_row"],
              [[r["line_number"], r["alert_id"], r["asset"], r["reason"], r["raw_row"]] for r in rejected])

    # --- reconcile against the Task 01 inventory ---
    reconciles, recon_note = None, "baseline inventory not found, reconciliation skipped"
    if baseline_path.is_file():
        with baseline_path.open(newline="", encoding="utf-8-sig") as f:
            base = {r["asset_id"]: int(r["alert_count"]) for r in csv.DictReader(f)}
        mine = {a: asset_totals[a] for a in register}
        reconciles = base == mine
        recon_note = "matches Task 01 inventory" if reconciles else \
            f"DIFFERS from Task 01 inventory (Task 01: {base}, now: {mine})"

    summary = {
        "input_file": str(input_path), "window_hours": hours, "rows_read": len(rows),
        "accepted": accepted, "rejected": len(rejected), "group_rows": len(analysis_rows),
        "windows": len(window_list), "reconciles_with_task01": reconciles,
        "rejected_rows": [{"line": r["line_number"], "alert_id": r["alert_id"], "reason": r["reason"]}
                          for r in rejected]}
    (outdir / "run-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(f"Input file     : {input_path.name}")
    print(f"Window size    : {hours} hours (UTC, start inclusive, end exclusive)")
    print(f"Rows read      : {len(rows)}")
    print(f"Accepted       : {accepted}")
    print(f"Rejected       : {len(rejected)}")
    print(f"Group rows     : {len(analysis_rows)} (asset x window)")
    print(f"Windows        : {len(window_list)}")
    print(f"Reconciliation : {recon_note}")
    for row in summary_rows:
        print(f"  {row[0]}  alerts {row[2]}  assets {row[3]}  high {row[4]}  {row[8]}".rstrip())
    for r in rejected:
        print(f"REJECTED line {r['line_number']} {r['alert_id']}: {r['reason']}")
    print(f"Wrote results to {outdir}")


if __name__ == "__main__":
    main()
