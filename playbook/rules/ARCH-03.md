# Why does changing the order things start in break the application?

Principles · P03

[MeatClutch playbook](../README.md) · Viewyonder

**ARCH-03 · Prevent circular dependencies**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Trace who needs whom. If the chain leads back to where you started, ask which part should own the decision. Check the data definitions as well as the code that runs.

## Show me

The orders module asks billing for a price. Billing imports the order registry during startup. Whichever loads first can see a half-built neighbour. Let orders supply the line items and have billing return a quote without looking up the order.

### Which loop survived?

Orders imports a quote from billing. Billing reads a default currency from orders. Each arrow below means “imports from”. Returning a quote creates no reverse arrow.

| Change | Source dependencies | Runtime imports | Startup risk |
| --- | --- | --- | --- |
| Billing reads the currency during initialisation | Orders → billing → orders | Loop | An early read may fail |
| Billing reads it inside a later call | Same loop | Loop | Startup may pass |
| Billing imports only an order type on the way back | Same loop | No reverse import after erasure | Type changes still travel both ways |
| Orders passes a currency value | Orders → billing | One direction | This loop is gone |

Within one feature a public file can re-export a helper whose caller imports through that same public file. Import the helper directly inside the feature. Also group files by owner and check again. Two separate files can create opposite module dependencies even without a file path back to itself.

## Convince me

Start both ways and inspect the source dependencies as well as the built program. Type-only imports may disappear at runtime yet still tie teams together. A startup test alone misses those. Moving everything into a common folder can hide the same ownership problem.

**Who owns the decision?** Pass a value when the caller chooses it. Pass a narrow writer when a feature needs to record something. Keep sequencing in the operation that owns the journey. Merge responsibilities that must protect one indivisible update. Extract a new module only if it owns a named promise you can test independently. A supplied callback can still trigger a second read. Test the number of effects.

After verifying the resolver, compare directed edges on cycles against the base revision. In the proposed TypeScript policy, block new cycles between modules including type-only paths, and new runtime cycles inside a module. Internal types that refer to each other without a runtime loop are advisory. Track unchanged cycles. Removing one loop cannot excuse a different new edge.

Inspect aliases, re-exports, source and emitted code. Show a short path and name unresolved loads. A forbidden import may exist without any loop. A temporary exception needs a reason, affected path, owner, risk, review trigger and compensating check.

### If you change or remove this rule

Permitting an internal type loop may keep related concepts together. Letting two independently released features require each other also ties their migrations together. Document who can change first.

### Where to look next

[ARCH-02](ARCH-02.md) · [ARCH-04](ARCH-04.md) · [CHECK-02](CHECK-02.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
