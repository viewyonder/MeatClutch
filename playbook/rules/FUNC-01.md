# Would splitting this function make the important steps harder to follow?

Principles · P01

[MeatClutch playbook](../README.md) · Viewyonder

**FUNC-01 · Preserve locality of behaviour**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Keep the steps of one job close enough to read in order. Give a decision its own name when the detail gets in the way or several callers must follow the same policy.

## Show me

A library checks membership, fines and stock before lending a book. Keep those three steps in sight. If fines depend on age, disputed charges and a holiday waiver, give just that calculation a name. Leave the loan write visible after all three checks.

### Now add a preview

The library lets members check a loan before visiting. The preview must give the same answer as the counter, even when two checks fail. A third operation lets members join a waiting list.

| Request | Membership suspended and fines due | Eligible but no copies left | Eligible and in stock |
| --- | --- | --- | --- |
| Preview | Suspended | Out of stock | Available, no loan |
| Borrow | Suspended | Out of stock | Record one loan |
| Join waiting list | Suspended | Accept the request | Offer the available book |

Start with the waiver calculation in the same file. When the preview arrives, give the ordered loan checks one owner. Only the counter records a loan. The waiting list can reuse the waiver without inheriting the stock check.

## Convince me

Try a suspended member with unpaid fines. Can you see which refusal wins and confirm that no loan starts? Three one-line wrappers would add three jumps without hiding anything difficult. Revisit the split when another desk needs exactly the same waiver.

Try removing guardian consent from a junior member's waiver. Check each missing condition independently, then check the complete waiver. The caller should still tell you when money or stock changes hands. Moving a helper to another module needs a reason of its own, such as a second team owning that policy. No line count settles either choice.

### If you change or remove this rule

Shorter functions might fit a team's style. Ask a new reader to trace a refusal and find the first write. If they have to read every helper to answer, the split has bought little.

### Where to look next

[FLOW-01](FLOW-01.md) · [SIMP-01](SIMP-01.md) · [SIMP-03](SIMP-03.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
