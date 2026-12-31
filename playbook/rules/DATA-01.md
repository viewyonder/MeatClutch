# If the trial period changes from 14 days, where should I change it?

Principles · P02, P09

[MeatClutch playbook](../README.md) · Viewyonder

**DATA-01 · Give values a clear source**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Find who decides the value. Name policy limits with their units and calculate other values from that source. Leave an obvious number close to the step that uses it.

## Show me

The trial page says 14 days but the renewal task waits 21. Give the plan a single trial length in days and derive the end date from the start. Display that same end date.

### Where should the value live?

| If the value means… | Put it here |
| --- | --- |
| The length of a matched path prefix | Use the prefix's length when slicing the path |
| A fixed trial of 14 days | A named number of days beside the trial policy |
| A duration the plan owner can change between releases | A checked setting supplied to that policy |
| An expiry already promised to a customer | The recorded expiry on that customer's trial |

A fixed plan can use a named constant. Only add a setting when someone needs to vary it independently. If they do, let one configuration reader translate raw environment values into checked settings. Load the value once for the operation. A separate 14-day refund policy still belongs to refunds.

## Convince me

Change the plan to 21 days and check the last free day and first billed day. Decide separately whether existing trials keep their promised end date. Naming the zero in an empty-list check would add little. Equal numbers alone tell you nothing about shared ownership.

Try a missing setting, a negative count and a valid duration. For a required setting, reject bad startup data before serving requests. Validate a reload before replacing the current setting. Check that an old promise survives a plan change. Changing a route prefix should require no second edit to a numeric offset. A warning about numbers may miss a one-per-account policy and accept a useless name like `x`. Review the reason for each value.

### If you change or remove this rule

Inlining a fixed duration can be reasonable in a tiny calculation. Once a second place repeats the policy, try changing it in one place and see which screen or scheduled task silently disagrees.

### Where to look next

[NAME-01](NAME-01.md) · [SIMP-03](SIMP-03.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
