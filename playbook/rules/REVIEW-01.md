# My assistant says it’s finished. What did it actually check?

Principles · P08

[MeatClutch playbook](../README.md) · Viewyonder

**REVIEW-01 · Use the same evidence standard for people and agents**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Ask for evidence that fits the risk, whoever did the work. Find out what changed, what ran, what failed, what was skipped and what could still go wrong.

## Show me

A contributor reports that all tests passed after changing the refund deadline. Compare the changed comparison with the tests that ran. If only days 1 and 15 ran, record day 14 as unchecked. Ask for that result before accepting the change.

### Compare two reports

> “Both routes returned the right answer. Four tests passed.”

> “I checked replies before and at expiry through the website and tool. I did not count writes. The tool might still save a booking it reports as expired.”

The second report is more useful even though it describes exactly the same run. Now try this invented result at the first expired instant.

| Route | Expected reply | Actual reply | Expected writes | Actual writes |
| --- | --- | --- | ---: | ---: |
| Website | Expired | Expired | 0 | 0 |
| Tool | Expired | Expired | 0 | 1 |

Move the tool's decision before the write. Rerun both routes just before and at expiry. Name the tests and link the result for the revision you actually reviewed.

## Convince me

Read the diff and test output whether the author was a person or an assistant. Include failures, skipped checks and assumptions about time zones. A spelling correction warrants a shorter report. A green run gives little assurance about an omitted boundary.

### Hand off the remaining uncertainty

A useful handoff states the changed behaviour, affected paths, inputs, expected and observed results, failures, skips, assumptions and next check. For example, “The recording function saw zero calls at expiry. We have not exercised storage retries. A second write is still possible after a lost reply. Test that with the real adapter before release.”

Match the report to the diff and the actual test names. Two sets of four passing tests can omit different cases. A disclosed skip still leaves a required check open. Swap a human author for an assistant and ask whether the same evidence would suffice.

### If you change or remove this rule

Short reports suit routine changes. Keep a direct route to the evidence for consequential claims, or the reader must trust the author's confidence and reconstruct the risk later.

### Where to look next

[TEST-02](TEST-02.md) · [TEST-03](TEST-03.md) · [CHECK-01](CHECK-01.md) · [CHECK-02](CHECK-02.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
