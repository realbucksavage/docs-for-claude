# Incident report: {{short description of what broke}}

| | |
|------------|---------------------------|
| **Incident ID** | {{INC-123}} |
| **Severity** | {{SEV1 / SEV2 / SEV3 / SEV4}} |
| **Incident status** | {{Ongoing / Mitigated / Resolved}} |
| **Started** | {{YYYY-MM-DD HH:MM TZ}} |
| **Detected** | {{YYYY-MM-DD HH:MM TZ}} |
| **Resolved** | {{YYYY-MM-DD HH:MM TZ, or — while ongoing}} |
| **Duration** | {{e.g. 1h 23m, or — while ongoing}} |
| **Services affected** | {{comma-separated service names}} |
| **Incident lead** | {{name}} |
| **Report author** | {{name}} |
| **Report status** | {{Draft / In review / Final}} |
| **Last updated** | {{YYYY-MM-DD}} |

## Summary

<!-- Two to three sentences: what broke, who was affected, and how service was restored. A reader who stops here should know the outcome. -->

{{summary}}

## Impact

<!-- Quantify. Number or share of users/customers affected, failed requests or transactions, data lost or exposed, SLA/SLO breaches, revenue or contractual impact. State "None" for categories with no impact rather than omitting them. -->

- **Users affected:** {{count or percentage}}
- **Functionality affected:** {{what users could not do}}
- **Data:** {{lost, delayed, corrupted, exposed, or none}}
- **SLA/SLO:** {{breached or not, and by how much}}

## Timeline

<!-- One row per event, in order, all times in the same timezone as the header. Include the trigger (deploy, config change, traffic spike), first alert, escalation, each mitigation attempt, recovery, and all-clear. Source is where the event came from: alert name, deploy ID, person, log. -->

| Time | Event | Source |
|------|--------------------------------|------------|
| {{HH:MM}} | {{event}} | {{source}} |

## Root cause

<!-- The technical cause, stated as a fact about the system, not a person. Link the change, commit or config that introduced it. -->

{{root cause}}

### Contributing factors

<!-- Conditions that made the incident possible, larger or longer: missing tests, missing alerts, unclear ownership, capacity limits, documentation gaps. -->

- {{factor}}

## Detection

<!-- How the incident was noticed (alert, customer report, engineer), time from start to detection, and whether existing monitoring should have caught it sooner. -->

{{detection}}

## Resolution

<!-- What restored service: rollback, fix, failover, manual data repair. Separate mitigation (impact stopped) from resolution (cause fixed) when they differ. Note any cleanup still pending. -->

{{resolution}}

## Action items

<!-- Each item has one owner, a due date and a ticket. Priority: P1 (prevents recurrence, do now), P2 (reduces impact or time to detect), P3 (improvement). -->

| Action | Owner | Due | Ticket | Priority |
|--------------------------|----------|--------|--------|------|
| {{action}} | {{name}} | {{YYYY-MM-DD}} | {{ticket ID or link}} | {{P1 / P2 / P3}} |

## Lessons learned

<!-- Blameless: describe systems and processes, not individuals. -->

### What went well

- {{item}}

### What went wrong

- {{item}}

### Where we got lucky

- {{item}}

## Appendix

<!-- Optional. Graphs, log excerpts, queries used during diagnosis, related incidents. Delete this section if unused. -->
