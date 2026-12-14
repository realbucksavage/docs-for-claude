# Runbook: {{service or alert name}}

| | |
|------------|---------------------------|
| **Service** | {{service name}} |
| **Owner team** | {{team}} |
| **Environments** | {{e.g. production, staging}} |
| **Dashboards** | {{dashboard names or links}} |
| **Last reviewed** | {{YYYY-MM-DD}} |
| **Reviewed by** | {{name}} |

## Purpose

<!-- One or two sentences: what this runbook covers and when to use it. State what it does not cover. -->

{{purpose}}

## Prerequisites

<!-- Access, tools and permissions needed before starting: VPN, cluster context, database role, CLI versions. Someone paged at night should be able to check these in a minute. -->

- {{prerequisite}}

## Alerts covered

<!-- Each alert that should lead here. Urgency: Page (act now), Ticket (next working day). "Go to" is the first step to run, e.g. "Diagnosis step 2". -->

| Alert | Meaning | Urgency | Go to |
|----------------|------------------------|--------|------------|
| {{alert name}} | {{what it means for users}} | {{Page / Ticket}} | {{step}} |

## Diagnosis

<!-- Numbered steps, each with the exact command or query in a code block and what a normal and an abnormal result look like. End each branch with which Remediation step to run. -->

1. {{step}}

## Remediation

<!-- Numbered steps to fix each failure found in Diagnosis. Give exact commands. Mark steps that affect users or data, and say who must approve them. -->

1. {{step}}

## Rollback

<!-- Numbered steps to undo the remediation if it makes things worse. -->

1. {{step}}

## Verification

<!-- How to confirm the service is healthy: metrics and their normal values, a test request, alert cleared. -->

- {{check}}

## Escalation

<!-- Who to contact, in order, and when to move to the next level. -->

| Level | Contact | When |
|------|------------------|--------------------------|
| {{1}} | {{team or person, and how to reach them}} | {{condition}} |

## Related

<!-- Optional. Architecture docs, past incident reports, other runbooks. Delete this section if unused. -->
