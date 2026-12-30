# SWYNEX Cyber Security Internship

A collection of practical cybersecurity projects completed as part of the **SWYNEX Technologies Cyber Security Internship**.

This repository documents four progressive tasks focused on asset inventory, security alert analysis, incident triage, and incident response playbook development.

The projects use synthetic security data in an authorised practice environment to demonstrate practical technical skills, analytical thinking, validation, testing, and security operations workflows.

## About the Internship Projects

The four tasks follow a progressive security operations workflow. Each task builds on the outputs and knowledge gained from the previous one:

1. **Asset Inventory:** Identify and document authorised lab assets.
2. **Alert Analysis:** Organise and analyse security alerts by asset and time.
3. **Incident Triage:** Prioritise simulated incident candidates using evidence and document uncertainty.
4. **Incident Response:** Develop a structured response playbook with containment procedures, approval requirements, and escalation guidance.

Together, these projects demonstrate how security-related data can support investigation, prioritisation, and structured incident response.

## Project Progress

| Task | Project | Description | Status |
|---|---|---|---|
| 01 | Inventory Authorized Lab | Build and validate an inventory of authorised lab assets using synthetic security data. | Completed |
| 02 | Group Synthetic Alerts by Time and Asset | Analyse and organise security alerts into asset-based and time-based groups. | Completed |
| 03 | Incident Triage and Prioritisation | Evaluate incident candidates, assign priorities, justify decisions with evidence, and document uncertainty. | Completed |
| 04 | Incident Response Playbook | Develop a structured incident response playbook and apply it to prioritised incident candidates. | Completed |

## Projects

### Task 01 — Inventory Authorized Lab

**Objective:** Build an inventory of assets within a fictional authorised lab environment.

Key activities:
- Process synthetic security alert records using Python.
- Identify and document registered lab assets.
- Associate assets with owners, roles, and criticality levels.
- Validate input data and handle rejected records.
- Generate structured inventory reports.
- Implement tests to verify data processing and validation.

**Results:** Successfully processed 24 synthetic alerts, with all 24 accepted and no rejected records.

**Key skills demonstrated:** Python, CSV processing, data validation, asset inventory management, automated testing, and technical documentation.

[View Task 01](./task01-inventory/)

### Task 02 — Group Synthetic Alerts by Time and Asset

**Objective:** Analyse synthetic security alerts by grouping them according to affected assets and four-hour time windows.

Key activities:
- Process and validate security alert records.
- Group alerts by asset and time window.
- Generate alert analysis reports and window summaries.
- Identify windows containing high-severity alerts across multiple assets.
- Reconcile alert totals against the previous task's inventory.
- Test edge cases, including missing values, invalid records, empty input, and reversed input order.

**Results:** Successfully processed 24 synthetic alerts into 16 asset-time groups. All seven validation tests passed.

**Key skills demonstrated:** Python, security alert analysis, data aggregation, time-based analysis, input validation, automated testing, and reporting.

[View Task 02](./task02-alert-analysis/)

### Task 03 — Incident Triage and Prioritisation

**Objective:** Prioritise simulated incident candidates using available evidence and clearly document uncertainty.

Key activities:
- Identify incident candidates from previously analysed alert data.
- Develop an explainable scoring and prioritisation approach.
- Rank candidates using severity, alert volume, asset criticality, and other relevant evidence.
- Assign priority levels from P1 to P4.
- Document supporting evidence, confidence, limitations, and recommended next steps.
- Validate ranking consistency and test prioritisation edge cases.

**Key skills demonstrated:** Security alert triage, incident prioritisation, analytical reasoning, evidence-based decision-making, and uncertainty documentation.

[View Task 03](./task03-incident-triage/)

### Task 04 — Incident Response Playbook

**Objective:** Develop a structured incident response playbook that defines how simulated security incidents should be handled, contained, and escalated.

Key activities:
- Develop response procedures for supported alert types: `login_failed`, `policy_denied`, and `health_check`.
- Define incident response roles and responsibilities.
- Establish priority-based escalation requirements for P1–P4.
- Document verification, evidence preservation, containment, approval, and escalation procedures.
- Generate response plans using the 16 incident candidates from Task 03.
- Create response cards for high-priority candidates.
- Conduct a tabletop walkthrough to identify and address gaps in the response workflow.
- Implement automated validation checks to enforce playbook rules and response requirements.

**Results:** Successfully processed all 16 triage candidates, generated seven response cards, and passed all nine validation tests. A tabletop walkthrough was also completed to review the response procedures.

**Important:** This task involved developing and reviewing a written playbook. No live incident response, system modification, or real-world containment was performed.

**Key skills demonstrated:** Incident response planning, containment procedures, escalation management, evidence preservation, security documentation, tabletop exercises, and automated validation.

[View Task 04](./task04-response-playbook/)

## Technology and Tools

Technologies and tools used across the projects include:

- **Python** — scripting, data processing, automation, and validation.
- **CSV** — structured security data storage and processing.
- **Git and GitHub** — version control and project management.
- **PowerShell / Command Line** — executing scripts and managing project files.
- **Markdown** — technical documentation and reporting.
- **Automated Testing** — validating processing logic, edge cases, and response rules.

## Repository Structure

```text
internship-swynex/
│
├── task01-inventory/
│   ├── input/
│   ├── output/
│   ├── tests/
│   ├── validation/
│   └── README.md
│
├── task02-alert-analysis/
│   ├── input/
│   ├── output/
│   ├── tests/
│   ├── validation/
│   └── README.md
│
├── task03-incident-triage/
│   ├── input/
│   ├── output/
│   ├── tests/
│   ├── validation/
│   └── README.md
│
├── task04-response-playbook/
│   ├── input/
│   ├── output/
│   ├── tests/
│   ├── tabletop/
│   ├── validation/
│   ├── build_playbook.py
│   └── README.md
│
├── .gitignore
└── README.md
```

*Individual task folders contain their own implementation files, supporting data, outputs, tests, and documentation.*

## Learning Outcomes

Through these projects, I developed practical experience in:

- Processing and analysing structured security data.
- Understanding asset inventory and asset criticality.
- Working with synthetic security alerts and identifying patterns.
- Applying data validation and automated testing.
- Making evidence-based security prioritisation decisions.
- Documenting assumptions, limitations, and uncertainty.
- Developing structured incident response procedures.
- Understanding containment approvals and escalation workflows.
- Reviewing response procedures through tabletop exercises.
- Using Git and GitHub to maintain organised, reproducible projects.

## Important Notes

- All datasets used in these assignments are synthetic or fictional practice data.
- The projects were developed for educational purposes within an authorised lab context.
- Findings from synthetic alerts should not be interpreted as confirmation of real-world security incidents.
- The incident response playbook is a documented practice exercise, not a record of live incident handling.
- Prioritisation methods, assumptions, and limitations are documented within the relevant task folders.

## About This Repository

This repository serves as a record of my practical learning and development throughout the SWYNEX Cyber Security Internship.

The goal was to strengthen my foundations in cybersecurity, Python automation, security operations, incident analysis, and evidence-based decision-making while building projects that demonstrate my technical growth.

**Consistency over motivation. Always learning, building, and improving.**

---

**Internship:** SWYNEX Technologies Cyber Security Internship  
**Focus Areas:** Cybersecurity | Security Operations | Python | Security Data Analysis | Incident Response  
**Repository Maintainer:** 0xdavv
