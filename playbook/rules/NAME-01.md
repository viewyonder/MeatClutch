# Do “sent” and “delivered” mean the same thing to everyone here?

Principles · P02, P01

[MeatClutch playbook](../README.md) · Viewyonder

**NAME-01 · Name the domain concept**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Give each idea a consistent name where you use it. Include the role, effect or unit when a reader could mistake what the name promises. Translate a supplier’s terms when data enters your system.

## Show me

A mail provider returns “sent” when it accepts a request. The shop displays “delivered” as soon as it sees that reply. Translate the provider value to “accepted for sending” at the integration. Wait for separate delivery evidence before displaying “delivered”.

### Read the call without opening the function

Compare `send(a, b, 30)` with `scheduleReminder({ purchaserId, guestId, delayMinutes: 30 })`. The person paying may also be the guest. Naming the roles lets a reviewer spot a swap even when both identifiers have the same type. A single obvious argument such as `cancelReminder(id)` needs less ceremony.

A question like `canSend` should leave the queue untouched. Use `hasAddress` for a fact, `canSend` for permission and `shouldRetry` for a decision. Read them aloud in a condition. Prefer a positive test to a double negative. Distinguish a count from a collection and minutes from milliseconds.

## Convince me

Simulate an accepted message followed by a bounce. Read the screen, report and logs together. A consistent spelling check cannot catch a false promise. In a different service, “sent” may be perfectly clear if nobody relies on delivery there.

### Keep a small shared vocabulary

For projects adopting this convention, link `engineering/glossary.yml` from `AGENTS.md`. Give the glossary a format version and domain. Define consequential terms and update them in the same change as the code. For example, distinguish the purchaser from the guest and record which role a provider means by “customer” only after confirming it. A local loop variable needs no glossary entry.

Keep the external spelling at the boundary. A style check can flag awkward casing in hand-written code, but a blanket ban on “manager” could reject a person's actual role. Check real uses and false alarms before automating a local convention.

### If you change or remove this rule

If a team uses a different glossary, keep its location discoverable. Otherwise the next reader may infer delivery from acceptance and send a second message to the wrong person.

### Where to look next

[DATA-01](DATA-01.md) · [FUNC-01](FUNC-01.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
