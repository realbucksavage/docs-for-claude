# Orders API 2.4.0 release notes

| | |
|------------|---------------------------|
| **Version** | 2.4.0 |
| **Release date** | 2026-12-10 |
| **Release type** | Minor |
| **Previous version** | 2.3.2 |
| **Audience** | Partners |

## Highlights

- Orders can be filtered by fulfillment status.
- Webhook deliveries are retried for up to 24 hours instead of 1 hour.
- Rate limits are reported in response headers ahead of enforcement in 2.5.0.

## New features

- `GET /v2/orders` accepts a `fulfillment_status` filter (`pending`, `shipped`, `delivered`, `canceled`). See [Listing orders](https://example.com/docs/orders#list).
- Every response includes `X-RateLimit-Limit` and `X-RateLimit-Remaining` headers. Limits are not enforced in this release.

## Changes

- Webhook retries use exponential backoff for up to 24 hours. Previously, retries stopped after 1 hour.
- **Breaking:** `order.total` is now a string with two decimal places (`"42.50"`) instead of a number, to avoid rounding errors. See upgrade step 1.

## Fixes

- `GET /v2/orders/{id}` returned 500 for orders with a deleted shipping address. It now returns the order with `shipping_address: null`.
- Webhook signatures failed to verify when the payload contained non-ASCII characters.

## Deprecations and removals

- The `v1` orders endpoints are deprecated and will be removed on 2027-06-30. Use `v2`.

## Known issues

- Filtering by `fulfillment_status=delivered` can omit orders delivered in the last 5 minutes. Fixed in 2.4.1.

## Upgrade steps

1. Update code that reads `order.total` to parse it as a decimal string.
2. Read the `X-RateLimit-*` headers in your client and slow down when `X-RateLimit-Remaining` reaches 0, before limits are enforced in 2.5.0.
