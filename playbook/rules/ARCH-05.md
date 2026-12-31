# How do I check that the code respects the boundaries in our diagram?

Principles · P03, P08

[MeatClutch playbook](../README.md) · Viewyonder

**ARCH-05 · Test architectural boundaries**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Turn an important boundary into a check you can run on a developer’s machine and during review. Demonstrate a connection that should work and one that should fail for a specific reason.

## Show me

The architecture says pricing may read a product description but cannot import a database client. Make a tiny allowed example and a second one importing the client. Run the same check locally and in continuous integration.

### Try to fool a boundary check

Suppose only checkout coordinates pricing and payment. The web interface may call checkout. Keep these expectations separate from the file declaring permissions.

| Web interface imports | Expected finding |
| --- | --- |
| Checkout's public operation | Allowed |
| Payment's public operation | Forbidden direction |
| Checkout's internal row type through an alias | Private target |
| An alias the checker cannot resolve | Incomplete check |

Resolve the actual file using the project's settings. Check both who may depend on whom and which files they may use. In a disposable copy, permit payment directly. The direction test should now fail. Restore the declaration and expose the row type. The private-target test should fail instead.

## Convince me

Verify that the second example fails for the forbidden dependency. A misspelled path also fails but proves nothing about the boundary. A passing import check cannot establish what a dynamically loaded plug-in does. Inspect that path separately if it matters.

Check type imports, re-exports, aliases and literal dynamic imports. Distinguish external packages from unclassified local code. Test local unit tests and outside integration tests under their own permissions. Report computed paths the tool cannot follow. Give the owner a manual check until coverage returns.

A useful finding names the rule, source location, resolved target, reason and supported alternative. Run one command to test the checker and scan the source. Start with reporting. Once reliable, block failed checker tests and new forbidden dependencies at the declared level. For a module restriction compare directed module pairs, retaining each site as evidence. Review permission changes too.

The same imports can remain after someone removes the call that records a payment. Check the actual effect independently.

### If you change or remove this rule

A short-lived script may justify a manual check. Name the boundary at risk and show how a reviewer could spot a bypass before another route copies it.

### Where to look next

[ARCH-02](ARCH-02.md) · [ARCH-03](ARCH-03.md) · [CHECK-01](CHECK-01.md) · [CHECK-02](CHECK-02.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
