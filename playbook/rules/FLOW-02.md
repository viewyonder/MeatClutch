# The complexity checker flagged this code. What is actually hard to understand?

Principles · P01

[MeatClutch playbook](../README.md) · Viewyonder

**FLOW-02 · Review complex decisions**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Follow one real case and count how many earlier choices you have to remember. A warning tells you where to look. A long list of independent cases can be easy to read.

## Show me

A dispatch function has twelve independent parcel types. A shorter function nests three decisions about size, destination and customs. Follow a large international parcel. Which conditions must you remember by the time you reach the price?

### Count the work in two ways

A parcel requires a valid address, a paid fee and a printable label. Put each check inside the previous one. At the innermost check the reader must remember two earlier successes. Return on each failure instead and the success path reaches the end in the same order.

| Example | Independent path score | Reading effort score |
| --- | ---: | ---: |
| Three nested checks | 4 | 6 |
| Three early returns | 4 | 3 |
| Eight independent cases and a default | 9 | 1 |
| Five nested checks | 6 | 15 |

These illustrative counts use classic ESLint complexity and Sonar cognitive complexity conventions for these simple forms. Count one starting path plus each condition or non-default case. For mental effort, three nested checks cost 1 + 2 + 3. Three separate checks cost 1 + 1 + 1. A simple switch costs one. A path score is no prescription for how many tests to write.

## Convince me

A starting review threshold is above 10 for cognitive complexity (mental effort) or 8 for cyclomatic complexity (independent paths). Compare warnings with real mistakes before blocking changes. Splitting a clear switch can lower the score while making the rates harder to compare.

Pilot the two warnings independently on hand-written functions with fixed tool versions. Review tests separately and exclude generated output. Sample functions above and below each limit. Did the warning reveal a hard decision or miss a misleading name? Check overlapping failures before and after flattening. A single expression can be enough when all you need is yes or no.

Only consider blocking after calibration. Compare the same function with identical tools on both revisions. For an agreed limit, flag new crossings or increases above it. Allow unchanged and improving cases. Review ambiguous renames and documented exceptions separately. These trial numbers impose no gate.

### If you change or remove this rule

Dropping scores removes noise and also removes a prompt to inspect neglected branches. Ask reviewers to identify a path that is difficult to follow and the check that protects it.

### Where to look next

[FLOW-01](FLOW-01.md) · [CHECK-02](CHECK-02.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
