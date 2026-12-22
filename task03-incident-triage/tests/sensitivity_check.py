#!/usr/bin/env python3
"""How much does the ranking depend on the invented asset criticality?

Re-ranks the real data under different criticality settings, using the independent
check in tests/independent_check.py, and compares each result with the real run.
Run from the project folder:  python3 tests/sensitivity_check.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import independent_check as ic  # noqa: E402

DATA = HERE.parent / "input" / "practice-data.csv"
REAL = dict(ic.CRIT)
base = ic.ranking(str(DATA))
base_band = {c: b for c, _, b in base}
base_top3 = [c for c, _, _ in base[:3]]
print(f"Real run (LAB-01 high, LAB-02 medium, LAB-03 low)\n  P1: {[c for c, _, b in base if b == 'P1']}\n")


def show(label, crit):
    ic.CRIT.clear()
    ic.CRIT.update(crit)
    r = ic.ranking(str(DATA))
    top3 = [c for c, _, _ in r[:3]]
    changed = sum(1 for c, _, b in r if base_band[c] != b)
    print(f"{label}\n  P1 candidates : {[c for c, _, b in r if b == 'P1']}"
          f"\n  top 3 ranks   : {top3}"
          f"\n  band changed vs real run: {changed} of {len(r)}"
          f"\n  #1 candidate unchanged: {top3[0] == base_top3[0]}; same top 3: {top3 == base_top3}\n")


show("All three assets equal criticality (medium)", {"LAB-01": 1, "LAB-02": 1, "LAB-03": 1})
show("Criticality ignored (0 for all)", {"LAB-01": 0, "LAB-02": 0, "LAB-03": 0})
show("Reversed (LAB-03 most critical)", {"LAB-01": 0, "LAB-02": 1, "LAB-03": 2})
ic.CRIT.clear()
ic.CRIT.update(REAL)
