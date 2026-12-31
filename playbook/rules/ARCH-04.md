# Who opens this connection and who closes it if startup fails?

Principles · P03

[MeatClutch playbook](../README.md) · Viewyonder

**ARCH-04 · Assemble dependencies at the entry point**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Connect the parts at startup. Give each shared resource one owner who knows when to open it, when to close it and how to clean up if the next step fails.

## Show me

Startup opens a database and then a report writer. The writer fails to open. The startup code still owns the database and must close it before returning the error. Once running, pass the writer to the report operation instead of opening one per report.

### Follow the handles

The place where a running program chooses its real dependencies is often called the composition root. Give each separately started program one such place. A small command can do this in its main function. Importing a feature for a test should never start the server.

```text
validate settings
open writer
try
    start listener with handlers that use this writer
    try
        wait for shutdown
    finally
        stop accepting requests and finish outstanding work
finally
    close writer
```

If starting the listener fails, the outer cleanup still runs. If the listener opened one socket and failed to open the next, its own startup function closes that first socket before returning the error. Ownership transfers only when the caller receives a usable handle.

## Convince me

Substitute a writer that fails, then one that works. Count opens and closes after failed startup and normal shutdown. A short-lived file used by only one operation can belong to that operation. A shared connection needs one clearly named owner.

Give the handler a narrow function instead of a shared mutable registry. Pass each caller's identity with that request. Reusing the first caller's identity in a long-lived handler would answer for the wrong person. A framework can manage lifetimes if its registrations and disposal behaviour are visible and tested.

Simulate startup failure at each step. Then verify with real adapters that accepted requests finish before the writer closes. Set a timeout and decide what to do with unfinished writes. Keep the original failure visible if cleanup also fails. A forced process exit may prevent cleanup altogether.

### If you change or remove this rule

One-shot commands can wire a function directly. Without explicit ownership in a server, two callers might close the same borrowed connection or neither might release it.

### Where to look next

[ARCH-01](ARCH-01.md) · [ARCH-03](ARCH-03.md) · [ERR-01](ERR-01.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
