# How could an order be marked both cancelled and ready to ship?

Principles · P02, P09

[MeatClutch playbook](../README.md) · Viewyonder

**DATA-02 · Model valid states**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

If two answers cannot both be true, let the software record just one of them at a time. Keep the information each answer needs alongside it.

## Show me

A warehouse stores two flags, cancelled and ready. Both become true after two edits. Represent the stage as one of pending, ready or cancelled. Require a dispatch label only for ready orders. Make each caller decide what to do with a cancelled order.

### Tie the required fields to the answer

```ts
type Stage =
  | { kind: "pending", label?: never }
  | { kind: "ready", label: string }
  | { kind: "cancelled", label?: never }

function destination(stage: Stage): string {
  switch (stage.kind) {
    case "ready": return stage.label
    case "pending": return "Packing desk"
    case "cancelled": return "Stop"
  }
  const missing: never = stage
  return missing
}
```

The word `never` rules out a label on two outcomes. This matters when an existing variable carries extra fields. Enable strict checking and `exactOptionalPropertyTypes` to catch even an explicit undefined label on these cases. Add a fourth stage and the last assignment should expose the missing branch. The type does not forbid every unrelated property.

## Convince me

Try constructing a cancelled order with a live label and importing the same invalid combination. Types can catch the first case, while the import still needs a check. Keep independent facts separate if cancellation and a historical shipment can genuinely coexist.

For a compile-only check, assign a ready stage without a label and a cancelled stage with one. Both should fail. Keep a narrowly documented `@ts-expect-error` test for a particular expected error and inspect the diagnostic without it. Check the whole incoming object separately at runtime. A nonempty label might still name a parcel already shipped. Test transitions against current state.

A small fixed list can supply both a parser and its allowed values. Independent facts such as paid and collected may deserve two flags. Two aliases of string do not prevent swapping identifiers. Use named roles or validated distinct types when mistakes are costly.

If you bypass checking with `any`, an assertion or a suppressed diagnostic, state what must hold, why the compiler cannot see it and which check supports it. Limit the exception to that spot.

### If you change or remove this rule

A simpler record saves declarations. Make the owner of each cross-field check explicit or every new reader must rediscover which combinations are impossible.

### Where to look next

[IO-01](IO-01.md) · [FLOW-01](FLOW-01.md) · [SIMP-03](SIMP-03.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
