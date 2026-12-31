# Which parts of this module can other teams safely rely on?

Principles · P03

[MeatClutch playbook](../README.md) · Viewyonder

**ARCH-02 · Define the public entry points of a module**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Publish a small, named set of things other teams can use, including the shapes of the data. Agree on the places they can import them from. Keep the freedom to rearrange the rest.

## Show me

An invoicing team offers a total and an invoice type through a single file called `public.ts`. A report imports a rounding helper from a private folder. Changing the helper now breaks the report. Decide whether the report needs a supported calculation or just the public total.

### Two separate permissions

The reports module may call invoicing. That permission covers the declared entry file. It does not cover every file under invoicing.

```yaml
version: 1
domain: shop
modules:
  reports:
    path: src/reports
    responsibility: Prepare customer statements
    public: [public.ts]
    mayDependOn: [invoicing]
  invoicing:
    path: src/invoicing
    responsibility: Calculate and issue invoices
    public: [public.ts]
    mayDependOn: []
```

Keep the intended boundaries in `engineering/architecture.yml` alongside the glossary and link both from `AGENTS.md`. Use stable names, non-overlapping directories and exact relative entry files. An empty list permits no other module. Report stale paths and unclassified files. Derive actual imports from code. Decide separately about external packages.

## Convince me

Move the helper and compile the report. Check type imports too. Export each promised name explicitly so a new internal helper stays private. A deliberately supported second entry point can be useful for a browser version. Declare it and test its consumers.

A one-file feature can expose that file. For several files, prefer named exports in `public.ts` or an established index. Avoid wildcard exports, including types and namespaces, unless a documented exception justifies them. Examine inferred return types too. A public function returning the database row makes every column a potential dependency.

Allow direct internal imports and local tests of helpers. Integration tests and other features should exercise the public contract. A setup-only entry point may need an extra audience check beyond the declaration. Compile after moving an internal file, then test the real permission decision. A supported import path cannot authorise a customer.

### If you change or remove this rule

Direct access saves an export today. Count how many outside callers must change if the database schema changes and how many could bypass the invoice audit.

### Where to look next

[ARCH-03](ARCH-03.md) · [ARCH-05](ARCH-05.md) · [NAME-01](NAME-01.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
