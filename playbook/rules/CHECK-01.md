# Which checks should run automatically, and which still need my judgement?

Principles · P08

[MeatClutch playbook](../README.md) · Viewyonder

**CHECK-01 · Automate repeatable checks and explain failures**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Automate checks that give useful, repeatable answers. Only let a reliable violation block a change. Say when a check could not finish and what someone can do next.

## Show me

The build rejects imports of a private billing module. Give the developer the importing file, the forbidden path, the supported alternative and the command to rerun. If the checker cannot read its configuration, report the check as incomplete.

### What should the command report?

Suppose the web route must ask checkout to reserve stock. It may never call the store directly. Try a permitted import, a direct import and a broken resolver. Then change the spelling to a supported alias. A substring search could miss the same dependency under its new name.

| Observation | Meaning | Response |
| --- | --- | --- |
| Checkout resolves through its public file | Allowed example works | Continue |
| Route directly imports the store | Proven violation of an adopted boundary | Identify route, line, target and supported replacement |
| Resolver cannot load its settings | Required evidence missing | Restore the settings and rerun |
| Function has eleven branches | Repeatable count, uncertain reading cost | Inspect the decisions and tests |

With the TypeScript and Bun profile, use the same full command locally and in continuous integration. Exit 2 for incomplete required verification, otherwise 1 for a blocking finding, otherwise 0. Preserve any known failures even when incompleteness takes precedence. These are conventions for a project adopting the profile. This playbook installs no gate.

## Convince me

Run a permitted import, a forbidden import and a missing configuration. Fix the forbidden case and rerun. Keep a naming suggestion advisory when reviewers often disagree. A reliable boundary violation can justify blocking a merge.

List applicable checks before running. Record revision, scope, settings, tool versions and expected tests. Reconcile actual results against that list. A crash, timeout, absent required tool, missing result or unexpected zero tests can leave the run incomplete. Keep independent checks running and explain exclusions. Never let an optional hook become the only way a required check runs.

Keep the engineering rule, project choice and checker settings distinct. One rule can need a compiler check, a behaviour test and human judgement. Validate references and reject contradictory settings. Show blockers and gaps first. Give a correction and rerun command. Test that a mechanical fix makes no further change on its second run. Measure costs before adding machinery and reuse only complete results with matching inputs.

### If you change or remove this rule

An expensive or unreliable check may deserve a specific review question instead. State what evidence the reviewer should inspect. An assistant's plausible explanation cannot replace a missing execution result.

### Where to look next

[ARCH-05](ARCH-05.md) · [FLOW-02](FLOW-02.md) · [CHECK-02](CHECK-02.md) · [REVIEW-01](REVIEW-01.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
