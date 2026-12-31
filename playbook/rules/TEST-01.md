# What should I check before I let an AI reorganise this code?

Principles · P06

[MeatClutch playbook](../README.md) · Viewyonder

**TEST-01 · Capture behaviour before risky refactoring**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Before reorganising risky code, capture what people can observe on a successful run and an important failure. Decide which old results are mistakes so you can change them deliberately.

## Show me

Before reorganising delivery pricing, capture the quoted total just below and at the free delivery threshold. Include an unsupported address. Record whether a rejected quote creates an order. Run those same checks after moving the calculation.

### A reply can hide two writes

Before extracting a booking decision, start each example with fresh state. Record the answer and the work the store sees.

| Condition | Reply | Reservation attempts |
| --- | --- | ---: |
| Closed and full | Closed | 0 |
| Open and full | Full | 0 |
| One remaining seat, successful store | Reserved | 1 |
| Store loses the confirmation | Unconfirmed | 1 |

Run the table against the original public operation and after the extraction. A second call might leave the first success message intact. Inspect the durable record as well as the attempts when testing the real store. Counting calls to a new internal helper would tie the check to the very structure you want to change.

## Convince me

If the old calculation charges twice on a holiday, identify that defect separately. Preserving every old result could preserve the bug. A rename with compiler coverage needs less preparation than moving the code that collects money.

Deliberately reverse the first two checks in a scratch copy. The overlap row should expose it. Simulate a second write and an automatic retry separately. Pick the cheapest boundary that reveals each mistake. If changing the web response, inspect the actual fields crossing that boundary. For time, supply the clock.

A characterisation test records current behaviour. If the old reply includes a private note, contain the disclosure, demonstrate the correction with synthetic data and keep the fix distinct from the reorganisation. Record what was intentionally changed.

### If you change or remove this rule

A low-risk rename can rely on existing coverage. For a risky change without a before-run, state which previous behaviour remains unknown and why the remaining evidence is sufficient or insufficient.

### Where to look next

[TEST-02](TEST-02.md) · [TEST-03](TEST-03.md) · [ERR-01](ERR-01.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
