# ADR-0007: Use a transactional outbox for order events

| | |
|------------|---------------------------|
| **Status** | Accepted |
| **Date** | 2026-11-04 |
| **Deciders** | Order platform team |
| **Supersedes** | ADR-0003 |
| **Superseded by** | — |

## Context

The order service writes an order to PostgreSQL and then publishes an `OrderPlaced` event to Kafka. The two steps are not atomic. In October, 0.4% of orders were saved without an event after Kafka timeouts, and fulfillment never picked them up. Support found them by hand from customer complaints.

ADR-0003 chose to publish directly from the request handler with retries. Retries do not cover a process crash between the database commit and the publish.

Constraints: no new infrastructure this quarter beyond what the platform team already runs (PostgreSQL, Kafka, Debezium for two other services), and order write latency must stay under 150 ms p99.

## Decision

We will write events to an `outbox` table in the same transaction as the order, and publish them to Kafka with Debezium change data capture.

- The order and its event commit together, so an order cannot exist without its event.
- Debezium is already operated by the platform team.
- The request path adds one insert, measured at 3 ms p99 in staging.

## Alternatives considered

| Option | Pros | Cons | Why not chosen |
|----------------|--------------------|--------------------|--------------------|
| Keep direct publish with retries (ADR-0003) | No change | Events lost on crash between commit and publish | Does not fix the problem |
| Poll the outbox table from the order service | No Debezium connector to configure | Polling load on the primary; ordering and locking logic to write | More code to own than a connector config |
| Kafka transactions with a two-phase commit | Atomic across both systems | PostgreSQL does not take part in Kafka transactions | Not possible with the current stack |

## Consequences

### Positive

- No lost order events, including on process crash.
- Event publishing no longer adds Kafka latency to the request path.

### Negative

- Events arrive 1–2 s later than with direct publish.
- Consumers must handle duplicate events, since Debezium delivers at least once.
- The `outbox` table needs a cleanup job.

### Follow-up work

- Add idempotency keys to the fulfillment consumer (ORD-482).
- Add a daily job to delete published outbox rows older than 7 days (ORD-483).

## Related

- ADR-0003: Publish order events from the request handler
- Incident INC-0039: Orders missing from fulfillment
