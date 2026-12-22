# SWYNEX Cyber Security Internship

A collection of practical cybersecurity projects completed as part of the **SWYNEX Technologies Cyber Security Internship**.

This repository documents my progress through four practical tasks focused on security data processing, asset inventory management, alert analysis, incident prioritisation, and security operations workflows.

The projects use synthetic security data in an authorised practice environment to demonstrate practical technical skills, analytical thinking, validation, testing, and documentation.

## About the Internship Projects

The internship tasks are designed to build practical cybersecurity skills through hands-on assignments. Each task builds on the previous one, introducing a new stage of working with security-related data.

Rather than treating each assignment as an isolated exercise, this repository brings the projects together into one structured portfolio.

## Project Progress

| Task | Project | Description | Status |
|---|---|---|---|
| 01 | Inventory Authorized Lab | Build and validate an inventory of authorised lab assets using synthetic security data. | Completed |
| 02 | Group Synthetic Alerts by Time and Asset | Analyse security alerts and organise them into asset-based and time-based groups. | Completed |
| 03 | Incident Triage and Prioritisation | Evaluate incident candidates, assign priorities, justify decisions with evidence, and document uncertainty. | In Progress |
| 04 | Final Internship Task | Project details and deliverables will be added upon completion. | Upcoming |

## Projects

### Task 01 — Inventory Authorized Lab

**Objective:** Build an inventory of assets within a fictional authorised lab environment.

Key activities:
- Process synthetic security alert records using Python.
- Identify and document registered lab assets.
- Associate assets with their owners, roles, and criticality levels.
- Validate input data and handle rejected records.
- Generate structured inventory reports.
- Implement tests to verify data processing and validation.

**Key skills demonstrated:** Python, CSV processing, data validation, asset inventory management, testing, and technical documentation.

[View Task 01](./task01-inventory/)

### Task 02 — Group Synthetic Alerts by Time and Asset

**Objective:** Analyse synthetic security alerts by grouping them according to affected assets and four-hour time windows.

Key activities:
- Process and validate security alert records.
- Group alerts by asset and time window.
- Generate alert analysis reports and window summaries.
- Identify windows containing high-severity alerts across multiple assets.
- Reconcile alert totals against the previous task's inventory.
- Test edge cases, including missing values, invalid severity levels, empty input, window boundaries, and reversed input order.

**Results:** Successfully processed 24 synthetic alerts, with all seven validation tests passing.

**Key skills demonstrated:** Python, security log analysis, data aggregation, time-based analysis, input validation, automated testing, and reporting.

[View Task 02](./task02-alert-analysis/)

### Task 03 — Incident Triage and Prioritisation

**Objective:** Prioritise simulated security incidents using available evidence and clearly document uncertainty.

Planned activities:
- Identify incident candidates from previously analysed alert data.
- Develop an explainable scoring and prioritisation approach.
- Rank candidates using severity, alert volume, asset criticality, and other relevant evidence.
- Document evidence, confidence levels, limitations, and recommended next steps.
- Validate the consistency and reliability of prioritisation results.

**Key skills being developed:** Security alert triage, incident prioritisation, analytical reasoning, evidence-based decision-making, and uncertainty documentation.

**Status:** In progress.

### Task 04 — Final Internship Task

The final task will be documented here after completion.

This section will include the project objective, implementation approach, deliverables, results, and technical skills demonstrated.

## Technology and Tools

Technologies and tools used across the projects include:

- **Python** — scripting, data processing, and automation.
- **CSV** — structured security data storage and processing.
- **Git and GitHub** — version control and project management.
- **IntelliJ IDEA** — development environment.
- **Command Line / PowerShell** — executing scripts and managing project files.
- **Markdown** — technical documentation.

Additional tools and technologies will be added as the projects progress.

## Repository Structure

```text
internship-swynex/
│
├── task01-inventory/
│   ├── input/
│   ├── output/
│   ├── tests/
│   ├── validation/
│   ├── screenshots/
│   └── README.md
│
├── task02-alert-analysis/
│   ├── input/
│   ├── output/
│   ├── tests/
│   ├── validation/
│   ├── screenshots/
│   └── README.md
│
├── task03-incident-triage/
│   └── (in development)
│
├── task04-final-task/
│   └── (to be added)
│
├── .gitignore
└── README.md
```

*The repository structure will be updated as additional tasks are completed.*

## Learning Outcomes

Through these projects, I am developing practical experience in:

- Processing and analysing structured security data.
- Understanding asset inventory and asset criticality.
- Working with synthetic security alerts and identifying patterns.
- Applying data validation and automated testing.
- Making evidence-based security decisions.
- Documenting assumptions, limitations, and uncertainty.
- Using Git and GitHub to maintain organised, reproducible projects.
- Communicating technical findings through clear documentation.

## Important Notes

- All datasets used in these assignments are synthetic practice data.
- The projects are developed for educational purposes within an authorised lab context.
- Findings from synthetic alerts should not be interpreted as confirmation of real-world security incidents.
- Prioritisation methods and analytical assumptions will be documented within the relevant task folders.

## About This Repository

This repository serves as a record of my practical learning and development throughout the SWYNEX Cyber Security Internship.

My goal is to strengthen my foundations in cybersecurity, Python automation, security operations, and evidence-based analysis while building projects that demonstrate my technical growth.

**Consistency over motivation. Always learning, building, and improving.**

---

**Internship:** SWYNEX Technologies Cyber Security Internship  
**Focus Areas:** Cybersecurity | Security Operations | Python | Security Data Analysis  
**Repository Maintainer:** 0xdavv
