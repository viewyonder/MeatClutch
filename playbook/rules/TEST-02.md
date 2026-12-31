# Could the app and the website agree and both be wrong?

Principles · P06

[MeatClutch playbook](../README.md) · Viewyonder

**TEST-02 · Test critical invariants across entry points**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Two routes can share the same mistake. Start with an answer you can work out independently, then check every route that could break the promise.

## Show me

The refund promise includes day 14. Both app and website call the same mistaken comparison and reject day 14. Write down the expected refunds for days 13, 14 and 15 from the promise. Exercise both routes and check the amounts returned.

### Reverse the people

In a self-service directory, only the signed-in employee can see their own display name. Try these cases through the operation, the website and the assistant tool. Compare the fields actually returned, including unexpected fields.

| Signed in | Requested | Expected |
| --- | --- | --- |
| Ada | Ada | Ada's name only |
| Ada | Ben | Denial, no name |
| Ben | Ben | Ben's name only |
| Ben | Ada | Denial, no name |

Passing the requested employee as both arguments would let everyone in. Always passing Ada as the caller could pass both Ada rows. A blanket refusal fails the first positive case. Compare the expected web status and tool result separately. If an audit entry is required, inspect it on refusals as well.

## Convince me

Temporarily exclude day 14 in the shared calculation. Each relevant route test should detect the mistake. Computing the expected result with the same helper hides the defect. Keep detailed arithmetic tests close to the calculation and route tests focused on the promise.

Keep the full decision table near its owner. Give each route enough examples to expose a bypass, swapped argument, extra field or missing effect. In-process tests that start with an already verified identity leave the actual sign-in boundary untested. Add a real integration check when that wiring changes.

Write down the conditions of the promise. A waiting list might legitimately accept a guest when booking rejects a full event. Requiring equal replies there would enforce a false agreement.

### If you change or remove this rule

If there's only one path, one maintained suite may do. Revisit that assumption as soon as a second route can bypass the shared decision.

### Where to look next

[TEST-01](TEST-01.md) · [IO-02](IO-02.md) · [SIMP-03](SIMP-03.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
