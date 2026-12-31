# Why did we choose this design, and when should we reconsider it?

Principles · P07

[MeatClutch playbook](../README.md) · Viewyonder

**DOC-01 · Explain consequential decisions**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Leave the next maintainer enough information to reconsider an expensive choice. Explain what ruled out the strongest alternative and what could make it worthwhile later.

## Show me

The team chose nightly stock imports because the supplier offered one file a day. Record the supplier schedule, the rejected live lookup, the risk of stale stock and who accepted it. Revisit when a second supplier offers live availability.

### A record a maintainer can challenge

> **Seat holds · Accepted in this example.** Keep the deadline quoted when the guest received the hold. Checkout, the expiry job and support should all use that instant. Recalculating from today's settings saves a stored field but changes existing promises. We accept the extra field. Revisit if the venue starts issuing different terms for existing holds.

At 12.00 one guest gets five minutes. At 12.01 the venue reduces the default to two minutes. The first guest keeps 12.05. A new guest at 12.01 gets 12.03. Try confirming both at 12.04. Only the first hold remains usable.

## Convince me

Ask a new maintainer whether polling every minute would improve freshness. Can they find the supplier agreement? A decision record without evidence can preserve an outdated assumption. Routine variable renames rarely warrant this work.

Deriving the deadline from the original policy version could also work if that version stays immutable and available. Try a longer default too. A test that never changes the policy cannot distinguish storing from recalculating.

Use a sentence beside a local surprise. Give a choice spanning several features a stable title, status, timing when relevant, evidence and a review trigger. Link the consumers to that record. When history gives no reason, label today's explanation as a hypothesis. A working link cannot establish the author's intent.

### If you change or remove this rule

Documenting every small edit buries important decisions. If you skip a record, check whether a future maintainer could still tell which seemingly redundant field protects a customer promise.

### Where to look next

[DATA-01](DATA-01.md) · [DOC-02](DOC-02.md) · [TEST-03](TEST-03.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
