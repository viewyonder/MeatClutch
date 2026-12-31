# These two calculations look identical. Should they change together?

Principles · P04, P09

[MeatClutch playbook](../README.md) · Viewyonder

**SIMP-03 · Share policy when callers must change together**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Ask who can change each calculation and why. Share a decision when changing one copy without the others would break a promise.

## Show me

Admission and travel insurance both start at 16. The insurer raises its limit to 18. A single minimum-age setting would now turn away a 17-year-old at the door. Keep the limits separate. Share the admission limit between the kiosk and reception.

### Where should sharing stop?

| Same event and guest | Preview | Booking | Waiting list |
| --- | --- | --- | --- |
| Closed and full | Closed | Closed | Closed |
| Open, full, missing required consent | Full | Full | Ineligible |
| Open, full, eligible | Full | Full | May join |
| Open, one seat, eligible | Available | Try to reserve | May join |

Share the order of rejection checks between preview and booking. Share just the age decision with the list. Passing a flag to skip capacity makes the list inherit each future booking rule by default. Reading the same fact about closure in two places can be sound when each operation owns its response. Only booking attempts a reservation.

## Convince me

Change only insurance and check both admission routes stay open to the same guest. Then change admission and check both routes move together. A shared age calculation might still be useful if both policies use the same birthday convention.

What if the last seat disappears after the preview? Check the shared answer at the same instant, then simulate an atomic reservation that returns full. The later outcome may legitimately differ. Change the shared decision to check capacity before closure. Both booking routes now agree on the wrong result for the first row. Keep expected answers independent of the helper.

A hold and an audit timer can both run for five minutes. At minute 60, extend the hold to ten. Expect expiry at 70 and audit at 65. Share a time conversion if needed. Keep those durations with their owners. Similarity and edits in the same commit are clues. Confirm intent before combining divergent implementations and preserve public boundaries.

### If you change or remove this rule

Copying a shared promise can leave one route stale. Combining independent choices can change a second route by accident. Keep at least one test of what must change and one of what must stay still.

### Where to look next

[DATA-01](DATA-01.md) · [FUNC-01](FUNC-01.md) · [TEST-02](TEST-02.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
