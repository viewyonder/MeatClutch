# Is this extra step worth it?

Principles · P04

[MeatClutch playbook](../README.md) · Viewyonder · Principle 4 · The cost of abstraction

**SIMP-01 · Make each abstraction earn its cost**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

**Would giving this decision a name make the rest of the story easier to follow?** If it would, give it a name. If you’d still have to look it up every time, keep the details in sight.

Imagine you’re training someone to take bookings. You give them three questions to ask, in order.

1. Is the event still open?
2. Is there a seat left?
3. Does the guest meet the age rules?

That last question has a story behind it. Guests aged 16 or over qualify. For younger guests, the venue must allow an exception, a guardian must be there and someone must have verified consent.

**I’d give the age rules their own place.** The person taking bookings can see the whole process at a glance. They can turn to the age rules when they need the details. The price is having to look in a second place.

If everyone simply had to be 16 or over, I’d write “Is the guest at least 16?” right there on the list. A separate page would just slow people down.

### Try it yourself

The event is open and there’s a seat left. A 15-year-old arrives with a guardian. The venue allows younger guests, but nobody has checked consent. **What answer should the guest get, however they book?**

<details>
<summary>Check your answer</summary>

Both the website and the booking tool should say **no**. A guardian is there, but consent still needs to be verified. If you’re reviewing work an AI did for you, try this same booking both ways.

</details>

Engineers call this way of putting details behind a name an **abstraction**. The useful question is what that name lets you safely skip.

[Show me the three designs](#show-me) · [Convince me with evidence](#convince-me) · [Back to the playbook](../README.md)

## Show me

[Tell me](#tell-me) · **Show me** · [Convince me](#convince-me) · [Playbook](../README.md)

**One guest, three designs.** A 15-year-old arrives with a guardian at an open event with a seat left. The venue allows an exception to its minimum age of 16. Now it requires verified consent too. The guest has none. Follow the guest from the website or the booking tool. We’ll call these two ways in *routes*.

| Design | Follow the request | Where consent changes |
| --- | --- | --- |
| A · Two copies | Each route checks the guest itself | Both routes |
| B · Shared decision | Either route calls the booking check, which asks about age | One helper |
| C · Separate policy | The booking check passes the guest to a policy object | One method |

In all three designs the guest should be turned away. In A, forget to change the tool and the guest gets in by switching routes. In B and C, both routes ask the same question in the same place.

**I’d choose B here.** You can read the reasons for turning someone away in order. A function is a named piece of work. Here the main function asks a smaller one, called a helper, to check the age rules.

```ts
if (event.closed) return "closed"
if (event.remaining === 0) return "full"
if (!meetsAgePolicy(event, guest)) return "ineligible"
```

The `!` means “doesn’t”. Read the last line as “If the guest doesn’t meet the age rules, they can’t book.”

**Two decisions are easy to confuse.** Sharing the booking check gives you one place to change consent. Naming the age check lets you skip its details. You could share the booking check and keep all the age rules inside it. That would still give you one place to edit.

### What if I’m changing an existing project?

Replacing `event.closed` with `checkStatus(event)` hides which status matters. If that function only reads the field, keep the direct check.

Now suppose you’ve forked a project and `previewBooking` simply forwards a request to `checkBooking`. An older integration might still call it by the old name. Check the published instructions, tests and known users before removing it. A search of your copy can miss people using the original. If there’s no history explaining the old name, treat compatibility as a possibility.

Ready to inspect the code? Each design assumes the inputs have already been checked. Being eligible still doesn’t reserve a seat. You can also [skip to the evidence](#convince-me).

### Inputs and outcomes in TypeScript

```ts
// types.ts
export type EventInfo = {
  closed: boolean;
  remaining: number;
  minimumAge: number;
  allowsGuardianException: boolean;
};
export type Guest = {
  age: number;
  guardianPresent: boolean;
  consentVerified: boolean;
};
export type Outcome = "closed" | "full" | "ineligible" | "eligible";
export type Check = (event: EventInfo, guest: Guest) => Outcome;
```

`type` gives a name to a shape. The vertical bars mean the result must be one of four strings. The arrow in the **type** of `Check` describes two inputs and a return value. In `const http: Check = (event, guest) => ...`, the arrow creates the actual function. TypeScript infers the input types from `Check`. The type alone cannot tell whether we checked closure first.

The web entry point is called `http` and the other is `tool`. Each comment naming a file starts a new file. The examples omit how a response gets sent to the caller.

### A · Keep a copy in each route

You can see the whole decision in one place while reading either route. Now remove the consent check from the tool alone. The same guest can bypass the requirement by changing how they book.

```ts
// http.ts
import type { Check } from "./types";
export const http: Check = (event, guest) => {
  if (event.closed) return "closed";
  if (event.remaining === 0) return "full";
  if (guest.age >= event.minimumAge) return "eligible";
  if (event.allowsGuardianException && guest.guardianPresent && guest.consentVerified)
    return "eligible";
  return "ineligible";
};

// tool.ts
import type { Check } from "./types";
export const tool: Check = (event, guest) => {
  if (event.closed) return "closed";
  if (event.remaining === 0) return "full";
  if (guest.age >= event.minimumAge) return "eligible";
  if (event.allowsGuardianException && guest.guardianPresent && guest.consentVerified)
    return "eligible";
  return "ineligible";
};
```

### B · Share one decision and name the exception

```ts
// booking.ts
import type { Check, EventInfo, Guest } from "./types";
export const checkBooking: Check = (event, guest) => {
  if (event.closed) return "closed";
  if (event.remaining === 0) return "full";
  if (!meetsAgePolicy(event, guest)) return "ineligible";
  return "eligible";
};

function meetsAgePolicy(event: EventInfo, guest: Guest): boolean {
  if (guest.age >= event.minimumAge) return true;
  return event.allowsGuardianException
    && guest.guardianPresent
    && guest.consentVerified;
}

// http.ts
import type { Check } from "./types";
import { checkBooking } from "./booking";
export const http: Check = checkBooking;

// tool.ts
import type { Check } from "./types";
import { checkBooking } from "./booking";
export const tool: Check = checkBooking;
```

Both routes refer to the same function. The early return accepts guests at the minimum age without checking consent. Below it, `&&` requires all three conditions. Even if the website became the only route, the helper could still make the exception easier to follow.

### C · Prepare for interchangeable policies

Keep the two entry files from B and replace its booking file with the four files below. Start reading at `checkBooking`. To explain a refusal, follow `evaluateAge`, find the object created at startup, then open `AgePolicy.allows`. Which of those steps would help with today's consent change?

```ts
// policy.ts
export interface Policy<T> {
  allows(input: T): boolean;
}

// age.ts
import type { EventInfo, Guest } from "./types";
import type { Policy } from "./policy";
export type AgeInput = { event: EventInfo; guest: Guest };
export class AgePolicy implements Policy<AgeInput> {
  allows({ event, guest }: AgeInput) {
    if (guest.age >= event.minimumAge) return true;
    return event.allowsGuardianException
      && guest.guardianPresent
      && guest.consentVerified;
  }
}

// factory.ts
import { AgePolicy, type AgeInput } from "./age";
import type { Policy } from "./policy";
export function createPolicy(): Policy<AgeInput> {
  return new AgePolicy();
}

// booking.ts
import type { Check, EventInfo, Guest } from "./types";
import { createPolicy } from "./factory";
const policy = createPolicy();

function evaluateAge(event: EventInfo, guest: Guest) {
  return policy.allows({ event, guest });
}

export const checkBooking: Check = (event, guest) => {
  if (event.closed) return "closed";
  if (event.remaining === 0) return "full";
  if (!evaluateAge(event, guest)) return "ineligible";
  return "eligible";
};
```

### What the extra pieces do

- An **interface** describes what a value must provide. Here it requires an `allows` method. A **generic** leaves a type open. Substitute `AgeInput` for `T` to see the exact argument. Both describe types and disappear when the program runs.
- A **class** is a recipe for objects. `new AgePolicy()` creates one. `implements` asks TypeScript to check the contract. The braces unpack the two fields of one object. This class stores no data between calls.
- A **factory** is a function that constructs a value. Here it always builds the same empty object. A factory that binds the configured seat store once and gives the application a usable reservation function saves real setup work.
- An **adapter** translates between representations, for example a denial into a web response saying access was denied. A **layer** groups a responsibility such as transport or application coordination. A chain of controller → service → manager that forwards identical arguments and results gives three places to set a breakpoint without explaining a single decision.

### Five ideas that are easy to confuse

| Concept | Question it answers | Booking example |
|---|---|---|
| Abstraction | Which idea can I use without knowing the details? | Does this guest meet the age policy? |
| Encapsulation | Who can touch the details? | Keep the predicate private to bookings and expose only the booking operation. |
| Indirection | What do I go through to reach the work? | A service calls a helper to check age. Each jump needs a reason. |
| Modularity | Which responsibilities belong together and what may depend on them? | Bookings owns eligibility. Seats owns the final reservation. |
| Reuse | Where else is the same implementation used? | A preview can use the predicate without reserving a seat. |

A public function could be widely reused while exposing every database field. Reuse alone says little about how much detail it hides.

### Decide how much structure you need

1. What is hard for a caller today? If nothing specific comes to mind, stay with the direct version.
2. Does detail obscure the decision? Try a local helper. Does the operation translate data or write to another system? Give that responsibility a narrow, clear boundary.
3. Are there real alternatives? Two agreed launches with different age limits may only need different values. If the decisions themselves differ, try a branch before introducing a common interface. A possible expansion someday gives you little to design against.
4. Can the reader skip detail and still see the order of checks and important effects? If so, keep the smallest form that achieves it. Otherwise revise the design.

[Tell me](#tell-me) · [Convince me](#convince-me) · [Back to the playbook](../README.md)

### Which requirement would change the design?

A signed commitment to support two independent policies at launch is a real variation, even before the first booking. Compare passing a selected function with building a registry of objects. When all organisers have the same rule, the registry makes today's reader trace a choice nobody can make.

## Convince me

[Tell me](#tell-me) · [Show me](#show-me) · **Convince me** · [Playbook](../README.md)

**All three designs can pass the same tests.** The difference becomes visible when someone changes a requirement or has to explain a failure. The original booking study tried 96 combinations through each route in each design. All passed. Then one missing condition in A changed the answer in exactly one case.

An open event had a seat. The venue allowed the exception. A 15-year-old had a guardian but no verified consent. With the consent check removed from the tool alone, the website declined and the tool accepted. That is a reason to share this decision. It does little to justify C's extra machinery.

**The strongest case against B** is that a single shared booking function could be short enough to read in one go. That option would avoid the second consent edit too. We didn’t test that fourth design or measure which version people understood better. If you only have one straightforward age limit, I’d keep the comparison in the booking function.

### What we counted

| Cost | A | B | C |
| --- | --- | --- | --- |
| Source files | 3 | 4 | 7 |
| File connections through imports | 2 | 5 | 10 |
| Imports needed at runtime | 0 | 2 | 4 |
| Places to edit consent | 2 | 1 | 1 |

Count the shared types file, exclude tests and count each directed pair of files once. Imports used only for type checking disappear when the code runs. Giving an existing function another name adds no step when it runs.

B and C take the same number of policy edits. C adds work when tracing the decision or checking that startup selected the right policy. That cost might be justified if organisers actually choose between independent policies. These counts describe the examples. They don't measure developer time or establish a maximum file count.

### Reproduce the disagreement

Combine open or closed, zero or one seat, exception allowed or forbidden, guardian present or absent and consent verified or missing. Try ages 15, 16 and 17 at a minimum of 16. Five yes-or-no choices times three ages give 96 cases.

Check each route against the requirement independently. Closure takes priority over capacity, then age. A guest at least 16 qualifies. A younger guest needs all three conditions. Repeat after removing only the tool's consent check in A. The original study reported that TypeScript still accepted the changed code.

An earlier walkthrough using Bun 1.4.4 and TypeScript 5.8.2 in strict mode reported the same result. Each design gave 192 expected answers. With the deliberate omission in A, the type check passed and exactly one of the 192 answers was wrong.

These examples exercise local functions. They cannot prove that real callers receive the right response or that simultaneous reservations are safe.

### A useful boundary with one implementation

An employee lookup must record each access decision before releasing information. If recording fails, the lookup must fail too. A function supplied by the caller lets us simulate that failure without taking the real audit service offline.

```ts
type AuditEntry = {
  actorId: string;
  targetId: string;
  decision: "allowed" | "denied";
};
type RecordDecision = (entry: AuditEntry) => Promise<void>;

function failingWriter(seen: AuditEntry[]): RecordDecision {
  return async entry => {
    seen.push(entry);
    throw new Error("Audit unavailable");
  };
}
```

Give the lookup `failingWriter(seen)` and check that it rejects with the audit error after recording exactly one attempt in the test array. Try both allowed and denied access. With a successful writer, only the allowed request should return a name. The original playbook reports that all four cases behaved as expected.

Supplying the writer from outside is **dependency injection**. The returned function remembers the test array, a property called a **closure**. Each test gets its own history. If a writer needs flushing at shutdown, leave that job with the code that opened it. The lookup only needs the ability to record a decision.

### A tidy interface can hide a race

A general storage interface with `find` and `save` looks reusable. Two requests could both read the last seat before either saves. A single `reserveSeatIfAvailable` operation can promise that checking and reserving happen together. Test two simultaneous requests for that last seat and require exactly one success. A good name alone gives no guarantee.

### What can we codify?

**Implement.** Put the consent requirement in the shared booking decision. Both routes then apply it on every request. Leave helper extraction and removal to a reviewer. An automatic rewrite could break a caller.

**Enforce.** Add two cases to the project's test suite for an open event with a seat and a guardian exception. Both routes must refuse the 15-year-old with a guardian and no verified consent, then accept the same guest with verified consent. Check each answer against the policy. Both routes could agree and still be wrong. Run these cases locally and in CI. Drop the consent condition in a disposable copy and confirm the refusal test fails.

**Detect.** A linter can flag a function that only forwards arguments. Treat the finding as a question for review.

**Judge.** The maintainer decides whether the name saves readers work or protects existing callers. The booking tests should still pass if the maintainer moves the age check inline and preserves the behaviour.

### Why a checker cannot settle this

The original study tried detecting functions that simply pass the same arguments on in order. Of four examples, it caught a redundant function and a useful compatibility function. It missed a function that reversed the arguments and C's wrapper that packed them into an object. That search can identify code to read. It cannot decide what to remove.

### Simplify existing code safely

1. Trace success, refusal and failure. Check published names, external callers, setup, error handling and writes. A local search can miss other people's integrations.
2. Capture the expected outcomes first. Include overlapping failures, missing consent and any required audit records. Resolve uncertainty about the promise before simplifying.
3. To move from C to B, keep the public booking operation and replace the policy object with the local age helper. Check references before removing setup or types. Keep an old public name if clients still need it.
4. Rerun type, behaviour and dependency checks after each step. Test the real connections between parts. A test for every forwarding function could lock in the very arrangement you're trying to simplify.

### What to ask a reviewer

Name one detail that can safely disappear from the caller, one obligation that must remain visible and one place the next reader has to visit. A diagram of imports can show extra steps. A recorded run can show the steps taken for one input. Neither establishes that an unobserved path is safe to delete.

### If you change or remove this rule

Removing SIMP-01 drops the explicit request to justify the extra step. It may shorten reviews. It also gives a reviewer less reason to question layers that only pass work along. Future sessions may suggest different code. Existing code stays as it is.

A replacement such as “only extract a function when it has two callers” would reject the useful age check above. If repeated explanations are the problem, keep the rule and ask for discussion only when a choice affects the design.

If you drop this rule, still ask who owns the decision, which callers must change together and whether you can follow the order of events. Agree those expectations explicitly with your team.

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me) · [Back to the playbook](../README.md)

### Where to look next

[FUNC-01](FUNC-01.md) · [SIMP-03](SIMP-03.md) · [ARCH-04](ARCH-04.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
