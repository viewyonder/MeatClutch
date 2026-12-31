# How do I get from a promise in the README to the code and test behind it?

Principles · P07

[MeatClutch playbook](../README.md) · Viewyonder

**DOC-03 · Connect the overview to code and tests**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Give readers a path from an important promise to the code that keeps it and the test that challenges it. Say whether a diagram describes an intention, the source or an observed run.

## Show me

Start with “customers can cancel before dispatch”. Link that promise to the cancellation handler, the decision about dispatch time and a test for a parcel already sent. Label the intended flow separately from a trace recorded during a run.

### Follow two journeys in this edition

**Why did a confirmation write at the deadline?** Start with [the promise made to the guest](DOC-01.md). Open [the confirmation example and its three tests](TEST-03.md). Find the comparison just before the write. At 10 the faulty version saves once. The corrected version saves nothing. If the request had already left the service, follow [the lost confirmation](ERR-01.md) instead.

**Why can one office see another office's records?** Start with [the staff number shared across offices](IO-02.md). Check where the caller and target enter. Use [the reversed identity cases](TEST-02.md) to challenge both entry points. Then follow [the required audit failure](ERR-01.md). A correct reply on the screen says little about the audit store.

## Convince me

Follow the links after moving the handler. A link can still resolve to an obsolete implementation. Generate changing file lists from source and keep the reason for the policy in prose. A small operation may need only a short worked example and one test link.

Label what a view shows. “Allowed” describes the declaration. “In the code” describes resolved imports. A possible sequence is an inference. A recorded run describes one input and revision. Give diagrams a plain text route so a reader can follow them offline.

Start with a question, hide the directory listing and ask a maintainer to locate the exact comparison, its reason and a case that would expose a mistake. Keep links to stable named destinations. Pin an incident to its historical revision. Generate changing inventories and avoid copying a second implementation into the overview.

### If you change or remove this rule

A small feature may need just one paragraph and two links. Remove a map if it adds no information, then check that a newcomer can still find the owner, evidence and unresolved questions.

### Where to look next

[DOC-01](DOC-01.md) · [TEST-03](TEST-03.md) · [IO-02](IO-02.md) · [TEST-02](TEST-02.md) · [ERR-01](ERR-01.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
