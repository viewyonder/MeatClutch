# How will we know if this bug comes back?

Principles · P06

[MeatClutch playbook](../README.md) · Viewyonder

**TEST-03 · Reproduce the defect and keep a regression test**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

When you can, make a small test show the original bug before fixing it. Keep that test and explain any part of the failure you could not reproduce.

## Show me

A ticket bought on the last valid day is rejected. Freeze the clock on that day and run the purchase through the failing route. Confirm that the failure is about expiry. Fix the comparison and keep the same test beside a next-day rejection.

### Which instant counts?

A ticket may include its final **day**. A temporary seat hold has a different contract. Its stored expiry is the first forbidden instant. Here is a small runnable JavaScript example of the faulty hold check.

```js
function confirm(now, expiry, save) {
  if (now > expiry) return "expired"
  save()
  return "confirmed"
}

for (const [now, expected, writes] of [
  [9, "confirmed", 1],
  [10, "expired", 0],
  [11, "expired", 0]
]) {
  let count = 0
  const reply = confirm(now, 10, () => { count++ })
  if (reply !== expected || count !== writes)
    throw Error("At " + now + " got " + reply + " with " + count + " writes")
}
```

Expect the check at 10 to report confirmation and one write. Replace just `now > expiry` with `now >= expiry`. Run the unchanged cases again. At time 10 you now expect expiry and zero writes.

## Convince me

Move the comparison back briefly in an isolated test. Does the check detect the original fault? If the original depended on an unavailable external clock, document the simulation and remaining uncertainty. A test that fails intermittently can conceal a recurrence.

A failing setup or missing import establishes nothing about the deadline. Record the affected version, trigger, actual effect and corrected result. Check any other route that can confirm a hold. This example counts calls. It cannot prove what a database persisted.

For a race, coordinate the two attempts instead of relying on sleep. Contain an active disclosure immediately and use invented records to demonstrate the problem. If a fix already landed, compare a safe copy of the old revision where feasible. A one-off data repair may call for reconciliation rather than a permanent test of a retired importer.

### If you change or remove this rule

Reuse a reliable existing test when it captures the defect. If reproduction would be unsafe, record the gap, what you checked instead and who will revisit the risk.

### Where to look next

[TEST-01](TEST-01.md) · [TEST-02](TEST-02.md) · [DOC-01](DOC-01.md) · [ERR-01](ERR-01.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
