# Design: Rate limiting for the public orders API

| | |
|------------|---------------------------|
| **Authors** | S. Novak |
| **Reviewers** | A. Rivera, M. Okafor |
| **Status** | In review |
| **Created** | 2026-11-18 |
| **Last updated** | 2026-12-02 |
| **Tracking ticket** | API-204 |

## Summary

The public orders API has no rate limits, and one partner's sync job caused two slowdowns in November. This design adds per-API-key limits at the API gateway using a token bucket stored in Redis. Partners get a default of 50 requests per second with per-key overrides. The trade-off is one Redis call per request, which adds about 1 ms of latency.

## Background

The orders API serves 14 partners, at about 900 requests per second at peak. On 2026-11-06 and 2026-11-20, one partner's sync job sent 3,000 requests per second for 20 minutes, which raised p99 latency for all partners from 180 ms to 2.1 s. The gateway (Envoy) has no limits configured; the only protection is the database connection pool.

## Goals and non-goals

### Goals

- Limit each API key to a configured request rate, default 50 per second with bursts up to 100.
- Return HTTP 429 with a `Retry-After` header when the limit is reached.
- Keep added p99 latency under 5 ms.

### Non-goals

- Limits per endpoint or per customer of a partner.
- Billing or quota by monthly volume.

## Proposed design

Envoy's global rate limit filter calls a rate limit service (`ratelimit`, the Envoy reference implementation) with the API key as the descriptor. The service keeps token bucket counters in the existing Redis cluster.

Limits are configured in `ratelimit/config.yaml`: a default for all keys and overrides for named keys. Changes deploy with the gateway config pipeline.

If the rate limit service or Redis is unavailable, Envoy allows the request (fail open) and increments a `ratelimit_unavailable` metric, which alerts after 1 minute.

Envoy's metrics are tagged with the API key, so a new dashboard shows allowed and rejected requests per key.

## Alternatives considered

| Option | Pros | Cons | Why not chosen |
|----------------|--------------------|--------------------|--------------------|
| Limit in the orders service | No gateway change | Requests still reach the service and use connections | Does not protect the service |
| Envoy local rate limits (per gateway pod) | No Redis dependency | Limit varies with pod count; 6 pods means 6× the limit | Inaccurate for per-key limits |
| Managed API gateway | Built-in quotas and partner portal | Migration of all routes and auth | Too large for the problem; revisit in 2027 |

## Risks

| Risk | Likelihood | Impact | Mitigation |
|----------------------|--------|--------|--------------------------|
| Default limit too low for a partner's normal traffic | Medium | High | Shadow mode for 2 weeks; set overrides from observed peaks before enforcing |
| Redis latency adds to every request | Low | Medium | Load test at 2× peak before rollout; fail open on timeout over 10 ms |
| Partners do not handle 429 responses | Medium | Medium | Notify partners 30 days ahead with retry guidance |

## Rollout

1. Deploy the rate limit service and Envoy filter in shadow mode: count and log over-limit requests without rejecting them.
2. After 2 weeks, review per-key peaks and set overrides for keys above the default.
3. Notify partners; enforce for one partner that has agreed to test.
4. Enforce for all keys. Roll back by switching the filter back to shadow mode, a config change with no deploy.

## Open questions

- Should internal services that call the public API be exempt? (A. Rivera)
- Is the shared Redis cluster acceptable, or does rate limiting need its own? (Platform team)
