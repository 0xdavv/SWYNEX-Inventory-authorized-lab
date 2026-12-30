# Response playbook: Northwind Practice Lab (fictional)

Written for the Swynex Cyber Security Internship, Task 04. Everything here is synthetic. The lab, the people, the response times and the approval rules are invented for the exercise. This playbook has not been run on any system, and the exercise rules say it must not be.

## 1. Purpose and scope

This playbook says what to do after the triage step has ranked an incident candidate. It covers three lab assets (LAB-01, LAB-02, LAB-03) and three kinds of alert (login_failed, policy_denied, health_check). It stops at containment and escalation. Recovery, rebuilding a machine and root-cause reports are out of scope.

A candidate is one asset in one 4-hour UTC window with at least one alert, as ranked in the Task 03 triage.

## 2. Ground rules

1. Verify first, then save evidence, then change anything. Every containment step comes after at least one verify step and one preserve step.
2. Every containment step has a named approver and can be undone. If a step cannot be undone, it is not in this playbook.
3. When the data is thin, choose the reversible step and escalate for a decision. Do not guess.
4. Do not hit back at a source address or probe it. Do not touch anything outside the lab's three assets.
5. Do not delete logs, and do not restart an affected asset before its logs are copied.
6. Do not loosen a policy or silence an alert to make it go away.
7. Keep passwords, keys and personal data out of tickets, chat and notes. Refer to an account by role or a short reference.

## 3. Roles

{{ROLES_TABLE}}

### Asset owners

{{ASSET_OWNERS_TABLE}}

If the asset owner cannot be reached within the time given in section 4, the Incident Lead can approve reversible steps alone and tells the owner as soon as they can be reached. This does not replace the Lab Manager's approval where a step names the Lab Manager. The Lab Manager is told either way.

## 4. Priority bands and response targets

The bands come from the Task 03 triage. The times are invented targets for the exercise.

{{ESCALATION_SECTIONS}}

## 5. Handling uncertainty

The alert data has no user names, source addresses or outcomes. The triage ranks what to look at first. It does not say what happened.

- Unknown stays unknown. Write "not known" in the notes and do not fill the gap with a guess.
- A candidate with low confidence gets its verify steps finished before any containment step.
- A high rating is the label the source gave the alert. Treat it as a reason to look, not as proof.
- A verified successful login after repeated failures raises the candidate to P1. A verified explanation, such as a planned change or a known fault, lowers it. Write down which check changed the band.
- If two checks disagree, escalate to the Incident Lead and record both.

## 6. Containment by event type

Each event type has its own steps. A candidate can have more than one event type, so follow every section that applies. Steps keep their own numbers.

Where more than one section applies, start with the section that holds the high alert. Finish the verify and preserve steps of every section before the first containment step of any section. Then ask the Incident Lead to approve all the containment steps you propose in one request, so no change is made to an asset before all of its evidence is saved.

{{CONTAINMENT_SECTIONS}}

## 7. Alerts on more than one asset

When two candidates in the same window each have a high alert, treat them as one incident until the checks show otherwise. One Incident Lead runs both. Look for something they share: the same source address, the same account, or the gateway host.

## 8. Evidence and communication

- Save log extracts, rule versions and any copies of an asset in the lab evidence folder. Name each item with the asset, the time you saved it (UTC) and who saved it.
- Send updates at the interval for the band in section 4. Each update says what is known, what is not known, what has been done, and what happens next.
- Keep one timeline for the incident, in UTC, with each action and who approved it.

## 9. Closing an incident

Close it only when the "close when" condition for its band is met. The closing note gives the cause, or says "not determined", lists what was done and what was undone, and lists anything still open. Remove every temporary block or access reduction by its expiry date, or write down why it stays.

## 10. What this playbook does not cover

- Recovery, rebuilding assets, and root-cause reports.
- Alert types other than the three above. A new alert type needs new steps before this playbook can be used for it.
- Real contact details, real tools and real network ranges. The lab is fictional, so none are given.
- Any claim that these steps work. They have not been tested on a system.
