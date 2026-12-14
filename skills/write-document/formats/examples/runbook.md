# Runbook: Order worker queue backlog

| | |
|------------|---------------------------|
| **Service** | order-worker |
| **Owner team** | Order platform |
| **Environments** | production |
| **Dashboards** | Order worker overview, Kafka consumer lag |
| **Last reviewed** | 2026-12-01 |
| **Reviewed by** | M. Okafor |

## Purpose

Use this runbook when order-worker falls behind on the `orders.placed` topic and orders are not reaching fulfillment. It does not cover Kafka broker failures; those go to the platform team.

## Prerequisites

- VPN connected and `kubectl` context set to `prod-eu-1`
- Member of the `order-platform-oncall` group (grants `deploy/scale` in namespace `orders`)
- Read access to the Kafka consumer lag dashboard

## Alerts covered

| Alert | Meaning | Urgency | Go to |
|----------------|------------------------|--------|------------|
| `order-worker-lag-high` | More than 5,000 unprocessed order events; orders delayed by over 5 minutes | Page | Diagnosis step 1 |
| `order-worker-error-rate` | More than 2% of events fail processing | Page | Diagnosis step 3 |
| `order-worker-lag-warning` | More than 1,000 unprocessed order events | Ticket | Diagnosis step 1 |

## Diagnosis

1. Check that all worker pods are running:

   ```
   kubectl -n orders get pods -l app=order-worker
   ```

   Normal: 6 pods `Running`. If any are in `CrashLoopBackOff`, go to step 3.
2. Check consumer lag per partition on the Kafka consumer lag dashboard. If lag is rising on all partitions and pods are healthy, the workers are under-provisioned: go to Remediation step 1.
3. Read recent errors:

   ```
   kubectl -n orders logs -l app=order-worker --since=15m | grep ERROR | tail -50
   ```

   If errors show `connection refused` to `inventory-api`, go to Remediation step 2. For other errors, escalate to level 2.

## Remediation

1. Scale the workers up to 12 replicas:

   ```
   kubectl -n orders scale deploy/order-worker --replicas=12
   ```

   Lag should start falling within 5 minutes. Do not go above 12; the topic has 12 partitions.
2. If `inventory-api` is down, page the inventory team (level 2 in their runbook). Order events are retried, so no data is lost while it recovers.

## Rollback

1. Scale the workers back to 6 replicas once lag is under 100:

   ```
   kubectl -n orders scale deploy/order-worker --replicas=6
   ```

## Verification

- Consumer lag under 100 on all partitions
- Error rate under 0.1% on the Order worker overview dashboard
- A test order placed in production reaches fulfillment within 1 minute
- Alerts resolved in the alerting tool

## Escalation

| Level | Contact | When |
|------|------------------|--------------------------|
| 1 | Order platform on-call (pager) | First response |
| 2 | Order platform lead, M. Okafor (pager, phone) | Not resolved in 30 minutes, or unknown errors |
| 3 | Platform team on-call (pager) | Kafka brokers or the cluster are unhealthy |

## Related

- Incident INC-0042: Checkout API returned 500s after cache config change
- ADR-0007: Use a transactional outbox for order events
