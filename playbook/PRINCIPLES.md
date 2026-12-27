# Nine principles

[Playbook](README.md) · Viewyonder · Edition 0.1.0

Use these questions to find the decision behind a change. The offline question index groups every rule by the principles it supports.

## P01 · Understandability

Make the whole behaviour easy to follow from entry to outcome, even when that takes a few more lines.

**Can I explain the successful path and the important failures without chasing incidental details?**

## P02 · Naming and data

Give domain concepts precise names and a single source of truth.

**If this concept changes, where would I edit it?**

## P03 · Architecture

Give each module a clear responsibility and make its dependencies visible.

**What does this module own, what does it depend on, and how could I verify both?**

## P04 · The cost of abstraction

Choose the simplest design that meets today's requirements.

**Compared with the simplest workable alternative, what does this design make easier or harder?**

## P05 · Trust, effects and failures

Make trust, effects and failures explicit.

**What do we trust and why, who may do what, and what might already have happened when a failure is reported?**

## P06 · Behavioural tests

Protect important behaviour with repeatable evidence.

**What important behaviour could break, and how do we know our checks would catch it?**

## P07 · Living documentation

Keep the system understandable as it changes.

**Can I trace an important behaviour from the overview to the code, explain why it works that way and check that the explanation still holds?**

## P08 · Automated verification

Automate repeatable checks. Require the same standard of evidence for the same risks, whoever made the change.

**What did we verify, did anything regress and what remains uncertain or needs judgement?**

## P09 · Shared knowledge

Share knowledge that must change together. Preserve independence where values merely happen to coincide.

**Would these parts always change together for the same reason?**

### When two principles pull in different directions

A second route needs the same answer as the first. One shared operation protects the promise, but the next reader now has to follow another call. Compare the two versions for a concrete failure. Keep the order visible and record why a second caller must follow it.

For shared knowledge, compare [a policy value](rules/DATA-01.md), [a valid outcome](rules/DATA-02.md), [a shared operation](rules/ARCH-01.md) and [two identical calculations](rules/SIMP-03.md). Keep independent test expectations capable of disproving the implementation.

[Attribution and licences](LICENSE.md)
