#!/usr/bin/env python3
"""Incident triage for Swynex Task 03 (fictional practice lab).

Turns validated alerts into ranked incident candidates and writes:
  triage_ranking.csv   one row per candidate, with score parts, priority, confidence,
                       evidence, uncertainty and a next step
  triage_notes.md      the written triage notes (the deliverable)
  rejects.csv          rows that failed a check, with the reason
  run-summary.json     counts for this run

A candidate is one asset in one 4-hour UTC window with at least one alert (the same
groups as Task 02). The score is a sum of small, written-down parts so every rank can
be explained. Row checks are the same as Tasks 01 and 02: bad rows are rejected and
listed, never fixed.

Exit codes: 0 ok, 2 file not found, 3 empty input / no data rows, 4 wrong header,
            5 invalid lab register.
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

# ---- scoring rules (my own judgement, see README) ----
WINDOW_HOURS = 4
SEV_POINTS = {"low": 1, "medium": 2, "high": 4}      # points for the highest severity in the candidate
SEV_RANK = {"low": 1, "medium": 2, "high": 3}        # used for tie-breaks
CRIT_POINTS = {"low": 0, "medium": 1, "high": 2}     # asset criticality from the synthetic register
VOLUME_CAP = 2                                       # +1 per extra alert, at most +2
LOGIN_POINTS = 1                                     # any login_failed in the candidate
CROSS_POINTS = 1                                     # a different asset had a high alert in the same window
BANDS = [("P1", 8), ("P2", 6), ("P3", 4)]            # score at or above the number; anything lower is P4
BOUNDARY_MINUTES = 60

OUTPUT_FILES = ["triage_ranking.csv", "triage_notes.md", "rejects.csv", "run-summary.json"]
GENERAL_GAPS = [
    "There are no user names, source addresses or outcomes in the alert data, so nothing here shows what actually happened.",
    "Severity is the label the source gave each alert. It was not checked independently.",
    "There are only 24 alerts over 24 hours and no record of what normal looks like, so there is no baseline to compare against.",
    "Owners, hostnames and criticality are invented for the exercise.",
    "Scores and cut-offs are my own choices. They rank what to look at first. They do not measure how likely an attack is.",
]
RANK_COLS = ["rank", "candidate_id", "asset_id", "hostname", "window_start", "window_end", "priority",
             "score", "pts_severity", "pts_volume", "pts_criticality", "pts_login_failed",
             "pts_cross_asset_high", "highest_severity", "alert_count", "confidence",
             "related_candidates", "evidence", "uncertainty", "next_step", "data_label"]


def fail(code, msg):
    print(f"ERROR: {msg}")
    sys.exit(code)


def load_register(path):
    if not path.is_file():
        fail(2, f"lab register not found: {path}")
    with path.open(newline="", encoding="utf-8-sig") as f:
        reg = {r["asset_id"]: r for r in csv.DictReader(f)}
    for a, r in reg.items():
        if r.get("criticality") not in CRIT_POINTS:
            fail(5, f"register criticality for {a} is '{r.get('criticality')}', expected one of {list(CRIT_POINTS)}")
    return reg


def parse_ts(value):
    if not TS_RE.match(value):
        return None
    try:
        return datetime.strptime(value, TS_FMT)
    except ValueError:
        return None


def check_row(row, seen_ids, register):
    """Same rules as Tasks 01 and 02. Returns a list of reasons; empty means the row is fine."""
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


def window_start(dt):
    return dt.replace(hour=(dt.hour // WINDOW_HOURS) * WINDOW_HOURS, minute=0, second=0, microsecond=0)


def fmt(dt):
    return dt.strftime(TS_FMT)


def band_for(score):
    for name, floor in BANDS:
        if score >= floor:
            return name
    return "P4"


def cand_id(asset, ws):
    return f"CAND-{asset}-{ws:%Y%m%d%H}"


def write_csv(path, header, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def describe(a):
    return f"{a['id']} {a['severity']} {a['event']} ({a['source']}) {a['dt']:%Y-%m-%d %H:%MZ}"


def build_uncertainty(c):
    """Specific doubts for one candidate. The general gaps apply to every candidate and live in the notes."""
    out = []
    if "login_failed" in c["events"]:
        out.append("login_failed alerts do not show how many attempts there were, where they came from, "
                   "or whether a login later succeeded.")
    if len(c["sources"]) == 1:
        out.append(f"Only {next(iter(c['sources']))} reported this, so no other source backs it up.")
    if c["has_high"]:
        out.append("The high rating is the source's own label and cannot be checked from this data.")
    if c["high_health"]:
        out.append("A high health_check may be a service or host fault and not an attack. The data does not say.")
    if c["cross_assets"]:
        out.append(f"{', '.join(sorted(c['cross_assets']))} also had a high alert in the same window. "
                   "The data cannot show whether the two are linked or just close in time.")
    if c["boundary"]:
        out.append(f"{', '.join(sorted(c['boundary']))} on the same asset is within an hour across the window "
                   "edge, so related activity may be split between two candidates.")
    if not out:
        out.append("No specific doubt beyond the general gaps.")
    return " ".join(out)


def build_next_step(c):
    if c["priority"] == "P4":
        return "Keep in the log. No action unless more alerts arrive on this asset."
    host, steps = c["hostname"], []
    if "login_failed" in c["events"]:
        steps.append(f"check authentication logs on {host} for how many attempts there were, where they came from "
                     "and whether any succeeded")
    if "policy_denied" in c["events"]:
        steps.append(f"review what the policy denied on {host} and whether the same denial repeats")
    if c["high_health"]:
        steps.append(f"check whether {host} had a service or host fault at the time")
    if not steps:
        steps.append(f"review the alerts on {host}")
    if c["priority"] == "P3":
        return f"When time allows: {steps[0]}."
    return "Next: " + "; ".join(steps) + "."


def build_notes(info, cands):
    L = []
    L.append("# Triage notes")
    L.append("")
    L.append("Synthetic practice data only. No real systems, people or customers.")
    L.append("")
    L.append(f"- Input: {info['input_name']} ({info['rows']} rows read, {info['accepted']} accepted, "
             f"{info['rejected']} rejected)")
    L.append(f"- Candidates: {len(cands)}. A candidate is one asset in one {WINDOW_HOURS}-hour UTC window "
             "with at least one alert.")
    L.append("- Priority bands: " + ", ".join(f"{b} {info['bands'].get(b, 0)}" for b in ("P1", "P2", "P3", "P4")))
    L.append(f"- Same groups as the Task 02 analysis: {info['recon_text']}")
    L.append("")
    if not cands:
        L.append("No valid alerts, so there is nothing to rank.")
        return "\n".join(L) + "\n"

    L.append("## Start here")
    L.append("")
    top = [c for c in cands if c["priority"] == "P1"] or cands[:3]
    for c in top:
        L.append(f"{c['rank']}. {c['id']}: {c['asset']} ({c['hostname']}), window starting {fmt(c['ws'])}, "
                 f"score {c['score']}, {c['priority']}, confidence {c['confidence']}")
    p1_windows = Counter(fmt(c["ws"]) for c in top)
    for w, n in sorted(p1_windows.items()):
        if n > 1:
            L.append("")
            L.append(f"{n} of these sit in the window starting {w}. Read them together: they share a window "
                     "and each has a high alert.")
    L.append("")
    L.append("## How the ranking works")
    L.append("")
    L.append("Each candidate gets points. The parts are shown for every candidate in triage_ranking.csv.")
    L.append("")
    L.append("| Part | Points |")
    L.append("|---|---|")
    L.append("| Highest severity in the candidate | low 1, medium 2, high 4 |")
    L.append(f"| Extra alerts | +1 for each alert after the first, at most +{VOLUME_CAP} |")
    L.append("| Asset criticality (from the invented register) | low 0, medium 1, high 2 |")
    L.append(f"| Any login_failed alert | +{LOGIN_POINTS} |")
    L.append(f"| A different asset had a high alert in the same window | +{CROSS_POINTS} |")
    L.append("")
    L.append("Bands: P1 is 8 or more, P2 is 6 to 7, P3 is 4 to 5, P4 is 3 or less.")
    L.append("")
    L.append("Ties are broken by highest severity, then more alerts, then earlier window, then asset ID, "
             "so the same input always gives the same order.")
    L.append("")
    L.append("Confidence means how sure I am that a candidate is worth analyst time, using only what is in the "
             "alert data. It is medium when the candidate has a high alert and either two sources reported it or "
             "another asset also had a high alert in the window. Otherwise it is low. It is never high, because "
             "there is nothing here to confirm what happened.")
    L.append("")
    L.append("## P1 and P2 candidates")
    L.append("")
    for c in [c for c in cands if c["priority"] in ("P1", "P2")]:
        L.append(f"### Rank {c['rank']}: {c['id']} ({c['priority']}, score {c['score']}, confidence {c['confidence']})")
        L.append("")
        L.append(f"- Asset: {c['asset']} ({c['hostname']}), owner {c['owner']}, criticality {c['criticality']}")
        L.append(f"- Window: {fmt(c['ws'])} to {fmt(c['we'])} (end not included)")
        p = c["parts"]
        L.append(f"- Score: severity {p['severity']} + extra alerts {p['volume']} + criticality {p['criticality']} "
                 f"+ login_failed {p['login_failed']} + other asset high {p['cross_asset_high']} = {c['score']}")
        L.append(f"- Evidence: {c['evidence']}")
        if c["related"]:
            L.append(f"- Related (same window, also has a high alert): {', '.join(c['related'])}")
        L.append(f"- What we do not know: {c['uncertainty']}")
        L.append(f"- Suggested next step: {c['next_step']}")
        L.append("")
    rest = [c for c in cands if c["priority"] in ("P3", "P4")]
    L.append("## P3 and P4 candidates")
    L.append("")
    if rest:
        L.append("| Rank | Candidate | Asset | Window start | Score | Priority |")
        L.append("|---|---|---|---|---|---|")
        for c in rest:
            L.append(f"| {c['rank']} | {c['id']} | {c['asset']} | {fmt(c['ws'])} | {c['score']} | {c['priority']} |")
    else:
        L.append("None.")
    L.append("")
    L.append("## What this data cannot tell us")
    L.append("")
    L.append("These gaps apply to every candidate above.")
    L.append("")
    for g in GENERAL_GAPS:
        L.append(f"- {g}")
    if info["rejects"]:
        L.append("")
        L.append("## Rows left out")
        L.append("")
        L.append("These rows failed a check and are not in the ranking. See rejects.csv.")
        L.append("")
        for r in info["rejects"]:
            L.append(f"- Line {r['line_number']} {r['alert_id'] or '(no ID)'}: {r['reason']}")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--input", default=str(HERE / "input" / "practice-data.csv"))
    ap.add_argument("--register", default=str(HERE / "input" / "baseline" / "lab-register.csv"))
    ap.add_argument("--baseline", default=str(HERE / "input" / "baseline" / "task02-alert_analysis.csv"))
    ap.add_argument("--outdir", default=str(HERE / "output"))
    args = ap.parse_args()

    input_path, register_path = Path(args.input), Path(args.register)
    baseline_path, outdir = Path(args.baseline), Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    for name in OUTPUT_FILES:  # remove stale results so an old run is never mistaken for this one
        (outdir / name).unlink(missing_ok=True)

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
                "triage could be mistaken for 'nothing to worry about'.")

    accepted_alerts, rejected, seen_ids = [], [], set()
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
        accepted_alerts.append({"id": row["alert_id"].strip(), "dt": parse_ts(row["timestamp"].strip()),
                                "asset": row["asset"].strip(), "event": row["event"].strip(),
                                "severity": row["severity"].strip(), "source": row["source"].strip()})

    cells, high_assets, by_asset = defaultdict(list), defaultdict(set), defaultdict(list)
    cell_of = {}
    for a in accepted_alerts:
        key = (window_start(a["dt"]), a["asset"])
        cells[key].append(a)
        cell_of[a["id"]] = key
        by_asset[a["asset"]].append(a)
        if a["severity"] == "high":
            high_assets[key[0]].add(a["asset"])
    boundary = defaultdict(set)  # alerts on the same asset close in time but in a different window
    for items in by_asset.values():
        for i, a in enumerate(items):
            for b in items[i + 1:]:
                if cell_of[a["id"]] != cell_of[b["id"]] and \
                        abs(a["dt"] - b["dt"]) <= timedelta(minutes=BOUNDARY_MINUTES):
                    boundary[cell_of[a["id"]]].add(b["id"])
                    boundary[cell_of[b["id"]]].add(a["id"])

    cands = []
    for (ws, asset), items in cells.items():
        items = sorted(items, key=lambda a: (a["dt"], a["id"]))
        reg = register[asset]
        top = max((a["severity"] for a in items), key=SEV_RANK.get)
        others = high_assets[ws] - {asset}
        parts = {"severity": SEV_POINTS[top], "volume": min(len(items) - 1, VOLUME_CAP),
                 "criticality": CRIT_POINTS[reg["criticality"]],
                 "login_failed": LOGIN_POINTS if any(a["event"] == "login_failed" for a in items) else 0,
                 "cross_asset_high": CROSS_POINTS if others else 0}
        score = sum(parts.values())
        sources = {a["source"] for a in items}
        has_high = top == "high"
        c = {"id": cand_id(asset, ws), "ws": ws, "we": ws + timedelta(hours=WINDOW_HOURS), "asset": asset,
             "hostname": reg["hostname"], "owner": reg["owner_name"], "criticality": reg["criticality"],
             "label": reg["data_label"], "parts": parts, "score": score, "priority": band_for(score),
             "top": top, "n": len(items), "events": {a["event"] for a in items}, "sources": sources,
             "has_high": has_high, "high_health": any(a["severity"] == "high" and a["event"] == "health_check"
                                                       for a in items),
             "cross_assets": others, "boundary": boundary[(ws, asset)],
             "confidence": "medium" if has_high and (len(sources) >= 2 or others) else "low",
             "evidence": "; ".join(describe(a) for a in items)}
        cands.append(c)
    cands.sort(key=lambda c: (-c["score"], -SEV_RANK[c["top"]], -c["n"], c["ws"], c["asset"]))
    by_ws_high = defaultdict(list)
    for c in cands:
        if c["has_high"]:
            by_ws_high[c["ws"]].append(c["id"])
    for rank, c in enumerate(cands, 1):
        c["rank"] = rank
        c["related"] = sorted(i for i in by_ws_high[c["ws"]] if i != c["id"])
        c["uncertainty"] = build_uncertainty(c)
        c["next_step"] = build_next_step(c)

    write_csv(outdir / "triage_ranking.csv", RANK_COLS, [[
        c["rank"], c["id"], c["asset"], c["hostname"], fmt(c["ws"]), fmt(c["we"]), c["priority"], c["score"],
        c["parts"]["severity"], c["parts"]["volume"], c["parts"]["criticality"], c["parts"]["login_failed"],
        c["parts"]["cross_asset_high"], c["top"], c["n"], c["confidence"], ";".join(c["related"]),
        c["evidence"], c["uncertainty"], c["next_step"], c["label"]] for c in cands])
    write_csv(outdir / "rejects.csv", ["line_number", "alert_id", "asset", "reason", "raw_row"],
              [[r["line_number"], r["alert_id"], r["asset"], r["reason"], r["raw_row"]] for r in rejected])

    reconciles, recon_text = None, "skipped, Task 02 analysis not found"
    if baseline_path.is_file():
        with baseline_path.open(newline="", encoding="utf-8-sig") as f:
            base = {(r["window_start"], r["asset_id"], int(r["alert_count"])) for r in csv.DictReader(f)}
        mine = {(fmt(c["ws"]), c["asset"], c["n"]) for c in cands}
        reconciles = base == mine
        recon_text = "yes" if reconciles else "no, they differ (expected when rows were rejected)"

    bands = Counter(c["priority"] for c in cands)
    info = {"input_name": input_path.name, "rows": len(rows), "accepted": len(accepted_alerts),
            "rejected": len(rejected), "bands": bands, "recon_text": recon_text, "rejects": rejected}
    (outdir / "triage_notes.md").write_text(build_notes(info, cands), encoding="utf-8")

    summary = {"input_file": str(input_path), "rows_read": len(rows), "accepted": len(accepted_alerts),
               "rejected": len(rejected), "candidates": len(cands),
               "bands": {b: bands.get(b, 0) for b in ("P1", "P2", "P3", "P4")},
               "reconciles_with_task02": reconciles,
               "rejected_rows": [{"line": r["line_number"], "alert_id": r["alert_id"], "reason": r["reason"]}
                                 for r in rejected]}
    (outdir / "run-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(f"Input file     : {input_path.name}")
    print(f"Rows read      : {len(rows)}")
    print(f"Accepted       : {len(accepted_alerts)}")
    print(f"Rejected       : {len(rejected)}")
    print(f"Candidates     : {len(cands)}")
    print("Priority bands : " + ", ".join(f"{b} {bands.get(b, 0)}" for b in ("P1", "P2", "P3", "P4")))
    print(f"Task 02 groups : {recon_text}")
    print("Ranking:")
    for c in cands:
        print(f"  {c['rank']:>2}. {c['id']}  score {c['score']}  {c['priority']}  confidence {c['confidence']}")
    for r in rejected:
        print(f"REJECTED line {r['line_number']} {r['alert_id']}: {r['reason']}")
    print(f"Wrote results to {outdir}")


if __name__ == "__main__":
    main()
