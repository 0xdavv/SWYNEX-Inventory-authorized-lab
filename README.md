# Task 01: Inventory authorized lab

Swynex Cyber Security Internship, Curriculum V2.
All data in this project is synthetic or fictional. No real systems, people, credentials or client records are used.

## What this project does

A SOC team cannot respond to an incident if it does not know what is in the network or who to call about it. This project builds that list for a made-up practice lab.

It takes the supplied alert file (`practice-data.csv`), checks every row against written rules, and produces an inventory with one row per lab asset. Each row shows the asset, its owner, and what the alert data says about it (how many alerts, how severe, which sources, first and last seen, and the IDs of the high-severity alerts).

## Fictional lab scope

**Northwind Practice Lab** is an imaginary small lab with three machines. It exists only for this exercise. Anything not listed below is out of scope.

| Asset | Hostname | Role | Owner | Owner role | Criticality |
|---|---|---|---|---|---|
| LAB-01 | lab-gw-01 | Lab gateway and VPN host | Amara Okeke (synthetic) | Lab Network Lead | high |
| LAB-02 | lab-app-01 | Practice application server | Tunde Bello (synthetic) | Application Owner | medium |
| LAB-03 | lab-ws-01 | Analyst practice workstation | Ngozi Eze (synthetic) | Lab Desktop Support | low |

The owner names, hostnames, roles, locations and criticality ratings were invented by me. The only thing that came from the supplied data is the asset ID (LAB-01 to LAB-03). This table is stored in `input/lab-register.csv`.

## Files and workflow

```
input/practice-data.csv      original, untouched (24 alerts)
input/data-dictionary.csv    original, untouched
input/validation-template.csv original, untouched
input/lab-register.csv       my synthetic asset owner table
        |
        v   python3 build_inventory.py
        |
output/inventory.csv         THE DELIVERABLE: one row per asset
output/rejects.csv           rows that failed a check, with reasons (empty on the real data)
output/run-summary.json      counts for the run
output/run.log               console output of the run

make_synthetic_inputs.py  -> tests/inputs/   four small bad-data files, each changing one thing
run_tests.py              -> validation/validation-results.csv, tests/evidence/*.log, tests/runs/*
```

## How to reproduce

Needs Python 3.8 or newer. No packages to install.

```
python3 build_inventory.py          # builds output/inventory.csv from the original input
python3 make_synthetic_inputs.py    # recreates the synthetic test files
python3 run_tests.py                # runs all 5 tests and rewrites validation/validation-results.csv
```

## Rules the script checks (my documented constraints)

The data dictionary only gives one example per field, so these rules are my own. I took the allowed values from what appears in `practice-data.csv`.

| Field | Rule |
|---|---|
| alert_id | not blank, format `ALERT-0000`, not a duplicate |
| timestamp | not blank, valid UTC ISO 8601 like `2026-01-01T08:00:00Z` |
| asset | not blank, must exist in `lab-register.csv` |
| event | not blank, one of: health_check, policy_denied, login_failed |
| severity | not blank, one of: low, medium, high |
| source | not blank, one of: lab-endpoint, lab-gateway, lab-service |

**Missing values are never filled in.** A bad row is left out of the inventory and listed in `rejects.csv` with the line number and the reason. Matching is case sensitive, so `High` is rejected rather than quietly corrected to `high`.

**Empty input stops the run.** If the file is missing, empty, has the wrong header, or has a header and no rows, the script exits with an error and writes no inventory. An all-zero inventory could be read as "no alerts happened", which is a worse mistake than no output.

## Result on the real data

24 rows read, 24 accepted, 0 rejected.

| Asset | Alerts | High | Medium | Low | High-severity alert IDs |
|---|---|---|---|---|---|
| LAB-01 | 9 | 3 | 2 | 4 | ALERT-0011, 0014, 0023 |
| LAB-02 | 7 | 2 | 1 | 4 | ALERT-0016, 0024 |
| LAB-03 | 8 | 1 | 7 | 0 | ALERT-0018 |

The window covered is 2026-01-01 08:00Z to 2026-01-02 07:00Z.

## Validation summary

Full detail is in `validation/validation-results.csv`. Logs are in `tests/evidence/`. Expected results are written in `run_tests.py` before the run. Observed results are read from the files the script produced, and pass or fail is computed by comparing the two.

| Test | Case | Input | Result |
|---|---|---|---|
| T01 | Normal input | original file | PASS: 24 accepted, counts 9 / 7 / 8 |
| T02 | Missing value | ALERT-0005 asset left blank | PASS: row rejected, not filled in, LAB-02 drops to 6 |
| T03 | Constraint violation | ALERT-0011 severity set to `critical` | PASS: row rejected, LAB-01 drops to 8 |
| T04 | Empty input | header row only | PASS: exit code 3, no inventory written |
| T05 | Unknown asset | ALERT-0024 asset set to `LAB-09` | PASS: row rejected, flagged as not in register |

T01 to T03 are the three cases the template asked for. T04 and T05 are extra.

## Assumptions

- The three assets in the data are the whole lab.
- Allowed values for event, severity and source are the ones seen in the practice file.
- Each row's `asset` value is trusted as the machine the alert is about. The `source` field (endpoint, gateway, service) says where the log came from and is not used to decide an asset's role.
- Timestamps are all UTC, as the `Z` suffix and the dictionary suggest.

## Limitations

- Owners, roles, hostnames, locations and criticality are invented. A real inventory would take them from a CMDB or from the owners themselves.
- The inventory knows only what the alerts show. An asset that never raised an alert still appears (from the register) but with zero counts and blank first and last seen.
- Each test changes one thing. Rules for duplicate alert IDs, bad timestamp formats, wrong column counts and case sensitivity exist in the code but are not covered by a test.
- The allowed value lists are an assumption. A legitimate new event type would be rejected until the list is updated.
- The practice data is regular (one alert per hour) and small. Nothing here has been tested at real log volumes.

## Hygiene check

No passwords, keys, real people or customer data are in any file. Every synthetic value is labelled (`(synthetic)`, `(fictional)`, or a `synthetic_` file name prefix).
