# The payment timed out. Is it safe to try again?

Principles · P05

[MeatClutch playbook](../README.md) · Viewyonder

**ERR-01 · Handle failures where a decision can be made**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

A timeout can mean the payment went through and the reply got lost. Find out what happened before charging again. Leave the decision with the part of the system that can check or recover safely.

## Show me

A payment provider records a charge but the reply gets lost. Keep the order pending with its operation reference. Ask the provider for the result before offering a second payment. Give support a safe reference and keep sensitive provider details out of the customer message.

### Stop the same purchase at different points

| Evidence | What the customer can trust | Next owner |
| --- | --- | --- |
| Card refused by the provider | This payment was declined | Checkout explains the decision |
| Client failed before sending | No attempt reached the provider | Caller may retry a temporary failure |
| Request sent, no confirmation | Payment status unknown | Payment service reconciles the attempt |
| Charge confirmed, email failed | Payment succeeded | Notification service recovers the receipt |
| Unexpected fault formatting the result | Only the last confirmed facts | Boundary returns safe wording and preserves the cause |

Try losing the reply once before a simulated commit and once afterwards. Both look unconfirmed to the caller. If the next call always succeeds, blindly repeating the request could produce one charge in the first case and two in the second. Record attempts, durable writes and the actual reply independently.

## Convince me

Simulate failure before the write and after it. Count charges and inspect what the customer sees. A retry can be appropriate if the provider guarantees that the same key cannot create a second charge within this window. A local simulation cannot establish that guarantee.

**What makes a repeat safe?** One logical operation needs a stable identifier across attempts. Verify the provider's scope, expiry and handling of simultaneous requests and changed payloads. A random new key on every attempt defeats duplicate protection. If safety is unknown, use an authorised status lookup or a person to reconcile it. Give one layer the retry budget, cap attempts and elapsed time, space retries out and respect cancellation. A client disconnect cannot undo a committed write.

Handle a failure where someone can recover, explain or own an effect. Otherwise pass it on. Translate documented failures into distinct outcomes. Preserve unexpected causes internally and expose a safe reference once. Never turn an outage into “sold out”. When recording an access decision is mandatory, block disclosure if recording fails. Losing an optional page-view count need not block access.

A resource owner must preserve cleanup and original failures. A batch owner distinguishes completed rows from outstanding work. A worker must observe failed jobs, limit redelivery and retain exhausted attempts for investigation. Test the real integration separately from the simulation.

### If you change or remove this rule

A small operation may need only one handler. Without a named owner for uncertainty, support and the caller may each repeat the same work.

### Where to look next

[IO-01](IO-01.md) · [IO-02](IO-02.md) · [ARCH-04](ARCH-04.md) · [TEST-03](TEST-03.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
