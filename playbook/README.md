# MeatClutch playbook

Develop software with understanding. Collaborate or delegate with an LLM — your choice. Retain the understanding. Own the decisions.

Start with [the nine principles](PRINCIPLES.md) or go straight to a question. In the offline download, open `QUESTIONS.md` in any Markdown reader. Each question has a short explanation, an example to follow and a way to challenge the advice. Read them in any order.

- Starting fresh? [Decide whether one export needs a dependency](rules/SIMP-02.md).
- Changing software you own? [Check a delegated change](rules/REVIEW-01.md).
- Exploring a fork? [Trace a promise from the README to a test](rules/DOC-03.md).

Ask what would change your mind. Keep the evidence you find and flag anything you cannot establish. Reading a rule does not adopt it. To customise a rule, keep an original, copy the Markdown into your project and record your reasons there.

## Codify the rules you can

Whenever you agree on a behaviour, ask what will make it happen next time, even if nobody remembers the conversation. Start with the project's own tools. Put a business decision in shared code, a formatting choice in the formatter or a dependency boundary in the linter. Give the team a check they can run locally and in CI without an LLM.

When applying a rule, ask four questions.

- **Implement.** Where does the project apply the behaviour? What can a tool safely fix automatically?
- **Enforce.** Which reliable failures should block a change? Give a passing example, a failing example and a way to rerun the check.
- **Detect.** What can a tool flag for inspection even when it might be right to leave the code alone?
- **Judge.** What still depends on context? Say who decides and what evidence would change the decision.

If a check cannot run, report the gap. If the same review comment keeps coming up, look for a way to encode it once. [See how this works for the booking decision](rules/SIMP-01.md#what-can-we-codify).

[Edition history](CHANGELOG.md) · [Licences and attribution](LICENSE.md)
