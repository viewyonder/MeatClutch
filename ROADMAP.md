# MeatClutch tower roadmap

## v0.2.0 · Read-only preview

Proposed behaviour for the [booking walkthrough](README.md#two-booking-routes-one-missing-check).

### See the review at a glance

Put a **repository tower** near the top of the README. Let a visitor follow the [booking example](examples/booking/README.md) from idle to review to proposal without installing anything. Label the walkthrough as a sample. In a real review, offer the same view on request with `$clutch Show me the tower for this booking review.`

- **Idle.** Place MeatClutch beside the building as a read-only inspector. Show which guidance is available and whether any review has run in this session. Installation alone inspects nothing.
- **Review.** Give the website and staff tool a shared top floor, with the booking decision, age policy and tests below. Keep the solid tower for the code as it stands. On a dashed “ghost” tower, highlight where a finding originates and which callers it affects. Label uninspected areas explicitly.
- **Proposal.** Keep the floors aligned. On the ghost tower, show how adding `guest.consentVerified` to the shared policy would affect both routes. Use a sample with that condition deliberately removed. Show expected outcomes separately from recorded test results.

Start with a compact diagram in the reply and a plain-text equivalent. Use labels and line styles alongside colour. Limit the view to the question under review. Cite the source for each finding and let the reader ask about any floor at **Tell me**, **Show me** or **Convince me** depth. Refresh on request from available evidence. No background monitoring, saved snapshots or project edits.
