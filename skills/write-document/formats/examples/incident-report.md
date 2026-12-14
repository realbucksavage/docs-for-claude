# Incident report: Checkout API returned 500s after cache config change

| | |
|------------|---------------------------|
| **Incident ID** | INC-0042 |
| **Severity** | SEV2 |
| **Incident status** | Resolved |
| **Started** | 2026-12-13 14:02 UTC |
| **Detected** | 2026-12-13 14:09 UTC |
| **Resolved** | 2026-12-13 15:25 UTC |
| **Duration** | 1h 23m |
| **Services affected** | checkout-api, order-worker |
| **Incident lead** | A. Rivera |
| **Report author** | J. Chen |
| **Report status** | Draft |
| **Last updated** | 2026-12-14 |

## Summary

A Redis connection pool limit lowered in a config change caused checkout-api to return HTTP 500 for 38% of checkout requests for 1h 23m. Reverting the config restored service.

## Impact

- **Users affected:** about 4,100 customers saw a failed checkout
- **Functionality affected:** placing orders
- **Data:** none lost; 212 carts expired and were not recovered
- **SLA/SLO:** checkout availability SLO (99.9% monthly) breached; month at 99.71%

## Timeline

| Time | Event | Source |
|------|--------------------------------|------------|
| 14:02 | Config change CFG-881 deployed, pool size 200 → 20 | Deploy log |
| 14:09 | `checkout-5xx-rate` alert fired | Alerting |
| 14:21 | Incident declared, SEV2 | On-call |
| 15:18 | CFG-881 reverted | Deploy log |
| 15:25 | Error rate back to baseline; all clear | Dashboard |

## Root cause

CFG-881 set the Redis connection pool size to 20 instead of 200. Under normal load, requests waited for a connection past the 2s timeout and failed.

### Contributing factors

- Config changes skip the staging load test.
- The pool exhaustion metric had no alert.

## Detection

The error-rate alert fired 7 minutes after the change. A pool-exhaustion alert would have fired within 1 minute.

## Resolution

Reverting CFG-881 at 15:18 restored the pool size. Error rate returned to baseline by 15:25.

## Action items

| Action | Owner | Due | Ticket | Priority |
|--------------------------|----------|--------|--------|------|
| Add range validation for pool size in config schema | J. Chen | 2026-12-20 | OPS-311 | P1 |
| Alert on Redis pool exhaustion | A. Rivera | 2026-12-22 | OPS-312 | P2 |

## Lessons learned

### What went well

- Alert fired within 7 minutes.

### What went wrong

- 57 minutes from declaration to revert; the config change was not checked first.

### Where we got lucky

- The change went out outside peak hours.
