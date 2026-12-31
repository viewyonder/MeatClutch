# Can we stop adding problems without fixing every old one first?

Principles · P08

[MeatClutch playbook](../README.md) · Viewyonder

**CHECK-02 · Prevent new violations while reducing existing debt**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Record the existing problems, then stop new ones you can identify reliably. Remove a problem from the record when it is fixed. Ask for a review when you cannot tell whether an old problem moved.

## Show me

A repository has eight old forbidden imports. A change fixes one and adds a different one. The total still says eight. Compare each finding against the accepted list and flag the new dependency. Remove the repaired item from the list.

### Decide what counts as the same problem

If the constraint applies to module relationships, compare the rule, caller and target. Two imports may describe one relationship. Keep both locations for the reviewer. A restriction on individual access sites needs separate occurrences. A line number alone changes when someone adds a comment.

Imagine a team has calibrated a blocking limit of 12 for a particular metric. These numbers illustrate the method and set no default.

| Same function | Decision |
| --- | --- |
| 11 to 13 | Block the new crossing |
| 15 to 16 | Block the increase |
| 15 to 14 | Allow the improvement and keep 14 after merge |
| 14 back to 15 | Block the lost improvement |
| 14 to 12 | Retire the finding after merge |

## Convince me

Reintroduce the repaired dependency and check that it is detected. Rename a file and review ambiguous matches before calling them new. A count is useful for progress, but it cannot show whether a change introduced a fresh violation.

Start by testing the check and reviewing the initial inventory. Compare the latest trusted target and candidate under equivalent settings. Separate new findings from removals and reconcile the target with the last approved inventory. Recheck a stale candidate. Advance the reference only after verified integration.

When a tool changes, run both configurations on the old revision to isolate newly visible debt. Missing coverage leaves the comparison incomplete. Record the exact scope, owner, risk, reason, compensating check and expiry or review trigger for a temporary exception. Keep it visible until resolved.

### If you change or remove this rule

Requiring every touched file to become clean can delay an urgent correction. Comparing only totals allows unrelated replacements. Choose a unit that preserves the improvement you care about.

### Where to look next

[CHECK-01](CHECK-01.md) · [ARCH-03](ARCH-03.md) · [FLOW-02](FLOW-02.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
