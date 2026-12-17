# Task 02: Analyze synthetic alerts

Swynex Cyber Security Internship, Curriculum V2.
All data in this project is synthetic or fictional. No real systems, people, credentials or client records are used.

## What this project does

Task 01 listed the machines in a made-up lab. This task looks at the alerts those machines raised and groups them by **time** and by **asset**, so an analyst can see where and when things happened instead of reading 24 lines one by one.

It builds on Task 01. It uses the same lab register, the same row checks, and it checks its totals against the Task 01 inventory.

## Files and workflow

```
input/practice-data.csv             original, untouched (24 alerts)
input/data-dictionary.csv           original, untouched
input/validation-template.csv       original, untouched
input/baseline/lab-register.csv     copy of the Task 01 synthetic asset owner table
input/baseline/task01-inventory.csv copy of the Task 01 deliverable (see FROM-TASK01.txt)
        |
        v   python3 analyze_alerts.py
        |
output/alert_analysis.csv           THE DELIVERABLE: one row per asset per 4-hour window
output/window_summary.csv           one row per window, all assets together, with flags
output/asset_window_matrix.csv      alert counts, assets down the side, windows across the top
output/rejects.csv                  rows that failed a check (empty on the real data)
output/run-summary.json             counts for the run
output/run.log                      console output of the run

make_synthetic_inputs.py -> tests/inputs/    five synthetic test files
run_tests.py             -> validation/validation-results.csv, tests/evidence/*.log, tests/runs/*
```

The baseline files are copies, not links, so this folder runs on its own. They are unchanged copies of the Task 01 files.

## How to reproduce

Needs Python 3.8 or newer. No packages to install.

```
python3 analyze_alerts.py           # builds the analysis from the original input (4-hour windows)
python3 make_synthetic_inputs.py    # recreates the synthetic test files
python3 run_tests.py                # runs all 7 tests and rewrites validation/validation-results.csv
```

Optional: `python3 analyze_alerts.py --window-hours 6` uses 6-hour windows instead.

## Decisions I made

| Decision | Why |
|---|---|
| **4-hour windows** | The data has exactly one alert per hour. Hourly groups would all have a count of 1 and show nothing. 4 hours gives 6 windows with several alerts each. |
| **UTC clock windows** (00:00, 04:00, 08:00 ...) | The timestamps end in `Z` (UTC). Windows sit on the clock so two people get the same groups. Start is inclusive and end is exclusive, so 12:00:00 belongs to the 12:00 window. |
| **Window size must divide 24** (1, 2, 3, 4, 6, 8, 12, 24) | Otherwise windows would drift across midnight and stop lining up with the clock. Anything else stops the run with exit code 5. |
| **Quiet windows are kept** | `window_summary.csv` lists every window from first to last, even ones with no alerts, so a gap is visible and not hidden. |
| **Same row rules as Task 01** | Blank values, bad formats, unknown assets, duplicate IDs and values outside the allowed lists are rejected and listed in `rejects.csv`. Nothing is filled in or corrected. |
| **Flag rule (my own)** | A window is flagged `HIGH_ON_MULTIPLE_ASSETS` when two or more different assets each raised a high-severity alert in it. The threshold of 2 is my choice. The brief does not define one. |
| **Reconciliation** | After grouping, the alert count per asset is compared to the Task 01 inventory. If a row was rejected, the two will differ, and the run says so. |

## Results on the real data

24 rows read, 24 accepted, 0 rejected. They form 16 asset-window groups across 6 windows, from 2026-01-01 08:00Z to 2026-01-02 08:00Z. The totals match the Task 01 inventory (LAB-01 9, LAB-02 7, LAB-03 8).

Alert counts per asset per window:

| Asset | 01 Jan 08:00 | 12:00 | 16:00 | 20:00 | 02 Jan 00:00 | 04:00 |
|---|---|---|---|---|---|---|
| LAB-01 | 1 | 1 | 2 | 1 | 2 | 2 |
| LAB-02 | 1 | 1 | 1 | 3 | 0 | 1 |
| LAB-03 | 2 | 2 | 1 | 0 | 2 | 1 |

Per window, all assets together:

| Window start | Alerts | High | Flag |
|---|---|---|---|
| 01 Jan 08:00 | 4 | 0 | |
| 01 Jan 12:00 | 4 | 0 | |
| 01 Jan 16:00 | 4 | 1 | |
| 01 Jan 20:00 | 4 | 2 | HIGH_ON_MULTIPLE_ASSETS |
| 02 Jan 00:00 | 4 | 1 | |
| 02 Jan 04:00 | 4 | 2 | HIGH_ON_MULTIPLE_ASSETS |

## What the analysis shows

1. **Volume does not separate the windows.** Every window holds exactly 4 alerts. Any difference between windows comes from severity and which assets were involved, not from how many alerts there were.
2. **High-severity alerts only appear in the second half.** The first 8 hours (the 08:00 and 12:00 windows) have no high alerts. All 6 high alerts fall between 18:00 on 1 Jan and 07:00 on 2 Jan (ALERT-0011, 0014, 0016, 0018, 0023, 0024).
3. **Two windows have highs on two assets at once.**
   - 20:00 on 1 Jan: ALERT-0014 on LAB-01 (login_failed, 21:00) and ALERT-0016 on LAB-02 (login_failed, 23:00). Same event type on two machines about two hours apart. This is the one worth a closer look first.
   - 04:00 on 2 Jan: ALERT-0023 on LAB-01 (health_check, 06:00) and ALERT-0024 on LAB-02 (policy_denied, 07:00). Different event types.
4. **The busiest single group is LAB-02 in the 20:00 window.** It has 3 alerts: two low policy_denied and one high login_failed (ALERT-0016).
5. **LAB-02 and LAB-03 are quiet in some windows.** LAB-03 has no alerts at 20:00 and LAB-02 has none at 00:00. LAB-03's only high is ALERT-0018.

LAB-01 is the gateway host in the invented register, with an invented criticality of high. That is why its three high alerts would matter most in a real case.

## Validation summary

Full detail is in `validation/validation-results.csv`. Logs are in `tests/evidence/`.

The expected results were written into `run_tests.py` before the run. I worked out the expected group table by hand from the raw file with a separate throwaway check, not with `analyze_alerts.py`. Observed results are read from the files the script produced, and pass or fail is computed by comparing the two.

| Test | Case | Result |
|---|---|---|
| T01 | Normal input | PASS: 24 accepted, 16 groups match the hand-worked table, 2 flagged windows, reconciles with Task 01 |
| T02 | Missing value (ALERT-0005 asset blank) | PASS: row rejected and not filled in, 15 groups, reconciliation reports the difference |
| T03 | Constraint violation (ALERT-0011 severity `critical`) | PASS: row rejected, LAB-01 16:00 group drops from 2 to 1 |
| T04 | Empty input (header only) | PASS: exit code 3, no output written |
| T05 | Alerts exactly on window edges | PASS: 11:59:59 in the 08:00 window, 12:00:00 and 15:59:59 in 12:00, 16:00:00 in 16:00 |
| T06 | Same alerts in reverse order | PASS: `alert_analysis.csv` identical to T01 |
| T07 | Window size 5 (does not divide 24) | PASS: exit code 5, no output written |

T01 to T03 are the three cases the template asked for. T04 to T07 are extra.

## Assumptions

- The three registered assets are the whole lab, and all timestamps are UTC.
- Allowed values for event, severity and source are the ones seen in the practice file (the data dictionary does not list them).
- Each row's `asset` value is trusted as the machine the alert is about.
- The Task 01 files are the correct baseline for this lab.

## Limitations

- **Tiny, regular data.** 24 alerts, one per hour. Nothing found here is evidence of a real pattern. The findings describe this file only. The "highs appear late" result rests on 6 alerts.
- **Fixed windows split clusters at the edges.** For example ALERT-0016 (23:00) and ALERT-0017 (00:00) are one hour apart but land in different windows. Sliding windows would catch that. I did not build them.
- **The flag threshold is my own choice.** Two assets with a high alert in one window is a reasonable starting rule but it is not a standard.
- **Only the 4-hour grouping is tested.** Other valid window sizes (1, 2, 3, 6, 8, 12, 24) are accepted by the code but not covered by a test.
- **Some rules are untested again.** Duplicate IDs, bad timestamp formats and wrong column counts exist in the code but have no test.
- **Owners, hostnames, roles and criticality are still invented** (from Task 01) and labelled synthetic.
- **Reconciliation compares counts only.** It would not notice two alerts swapping assets.

## Hygiene check

No passwords, keys, real people or customer data are in any file. Synthetic values are labelled (`(synthetic)`, `(fictional)`, or a `synthetic_` file name prefix).
