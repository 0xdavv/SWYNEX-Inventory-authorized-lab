#!/usr/bin/env python3
"""Independent hand-check of the expected triage ranking.

Written separately from triage_incidents.py and does not import it. It applies the
documented scoring rules in a different way, and prints the ranking the main program
SHOULD produce. The numbers in run_tests.py were copied from this output before the
main program was run.

Usage: python3 tests/independent_check.py <csv> [ALERT-ID ...]   (listed IDs are dropped,
which mimics a row being rejected)
"""
import csv
import sys
from collections import defaultdict

CRIT = {"LAB-01": 2, "LAB-02": 1, "LAB-03": 0}      # from the synthetic register: high / medium / low
SEV_PTS = {"low": 1, "medium": 2, "high": 4}
SEV_RANK = {"low": 1, "medium": 2, "high": 3}


def ranking(path, drop=()):
    rows = [r for r in csv.DictReader(open(path, newline="", encoding="utf-8-sig"))
            if r["alert_id"] not in drop]
    cells = defaultdict(list)
    for r in rows:
        day, clock = r["timestamp"].split("T")
        start = f"{day}T{int(clock[:2]) // 4 * 4:02d}:00:00Z"
        cells[(start, r["asset"])].append(r)
    high_assets = defaultdict(set)
    for (w, a), items in cells.items():
        if any(x["severity"] == "high" for x in items):
            high_assets[w].add(a)
    out = []
    for (w, a), items in cells.items():
        top = max(items, key=lambda x: SEV_RANK[x["severity"]])["severity"]
        score = SEV_PTS[top]
        score += min(len(items) - 1, 2)
        score += CRIT[a]
        score += 1 if any(x["event"] == "login_failed" for x in items) else 0
        score += 1 if (high_assets[w] - {a}) else 0
        band = "P1" if score >= 8 else "P2" if score >= 6 else "P3" if score >= 4 else "P4"
        cid = f"CAND-{a}-{w[0:4]}{w[5:7]}{w[8:10]}{w[11:13]}"
        out.append((-score, -SEV_RANK[top], -len(items), w, a, cid, score, band))
    out.sort()
    return [(o[5], o[6], o[7]) for o in out]


if __name__ == "__main__":
    for i, row in enumerate(ranking(sys.argv[1], set(sys.argv[2:])), 1):
        print(f"    {row!r},  # rank {i}")
