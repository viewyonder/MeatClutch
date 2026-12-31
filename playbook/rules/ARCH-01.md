# Can I change how people use the app without rewriting its business rules?

Principles · P03, P09

[MeatClutch playbook](../README.md) · Viewyonder

**ARCH-01 · Keep business decisions independent of transport**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Make it possible to ask the business question without running a website or opening a network connection. Each way into the application should translate its own request into the facts the decision needs.

## Show me

A returns desk reads a customer request, extracts a purchase date and passes that date and the return date to the refund decision. A scheduled job can use the same calculation without constructing a web request. Each route presents the answer in its own language.

### Follow one refund

Suppose each evaluated request must leave an audit entry. Both the staff screen and the overnight job can request refunds. Use this division of work.

| Step | Staff screen | Overnight job |
| --- | --- | --- |
| Translate | Read the signed-in operator and order number | Resolve the service identity and queued order |
| Decide | Check permission and dates | Apply the same checks with the service identity |
| Record | Await one audit entry, including denial | Await one entry under the same policy |
| Reply | Display a receipt or refusal | Record a completion or refusal in the job result |

Give the shared operation ordinary values and a recording function. Let it call the policy, record the decision and return only the permitted fields. Construct that smaller object explicitly. A narrower type annotation alone still leaves extra data on the original object. Here a failed mandatory audit prevents a success reply. Decide separately what happens if money has already moved.

## Convince me

Exercise days 14 and 15 directly and through both routes. Inspect imports for web framework dependencies. A thin page that only formats a date may need no shared policy. Moving the decision is worthwhile when another caller must honour the same promise.

Rename the web field and rerun the ordinary-value test. If a business calculation changes, look for a web request or response leaking into the policy. Check imports, type references and globals. Then exercise each real entry point with a recording writer. Check exactly one decision, no disclosure on refusal and each caller's own display.

Group code by feature and keep its dependencies visible. Functions in one file and explicit arguments can be enough. A genuine difference in authority belongs in the inputs. A static health page can answer directly without an extra operation.

### If you change or remove this rule

Combining translation with policy saves a jump for a single route. Before adding a second route, identify who would keep audit, permission and disclosure decisions consistent.

### Where to look next

[ARCH-02](ARCH-02.md) · [ARCH-04](ARCH-04.md) · [IO-02](IO-02.md) · [ERR-01](ERR-01.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
