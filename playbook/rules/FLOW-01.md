# When two things go wrong, which one should the user hear about first?

Principles · P01

[MeatClutch playbook](../README.md) · Viewyonder

**FLOW-01 · Preserve decision intent**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

When the first problem determines the answer, put the checks in the order you want people to experience them. Make that order easy to see when someone edits the code.

## Show me

A voucher has expired and its balance is zero. Support promised to explain expiry first. Return the expiry message before checking the balance. A rewrite that tests balance first changes the advice even if both reject the purchase.

### Choose a structure that tells the story

For a checkout that accepts one voucher, the decision might read like this.

```ts
function refusal(expired: boolean, balancePence: number) {
  if (expired) return "expired"
  if (balancePence === 0) return "empty"
  return "usable"
}
```

Once there is one known answer, a table can translate it to a label. Check outside values before looking them up. A table of labels cannot decide which of two errors wins.

If a success carries a balance and a refusal carries a reason, handle each shape separately. In TypeScript, an exhaustive switch can make a forgotten shape a compile error. For two simple alternatives an ordinary if and else may read better.

## Convince me

Test each failure alone, both together and a usable voucher. Check the message and the untouched balance. If a form promises every correction at once, collecting errors serves that promise better than stopping at the first one.

**What if several vouchers qualify?** A caller might choose the oldest first or spend the smallest balance first. Pass a selection function only when that variation is real. With equal balances, specify whether the first voucher wins. Feed both selectors the same ordered list and check the tie. On a rejected order neither selector should run. Add a temporary reason and result shape to see whether the label table and the result handler both expose gaps.

### If you change or remove this rule

A team can choose a different control structure. Keep a test that names which failure wins or which set of errors must be reported. Without it, rearranging two lines can change what support tells the customer.

### Where to look next

[FUNC-01](FUNC-01.md) · [DATA-02](DATA-02.md) · [FLOW-02](FLOW-02.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
