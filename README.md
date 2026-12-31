# MeatClutch by Viewyonder

**MeatClutch is a playbook for making software decisions you can explain.** Use it when you’re writing code, reviewing an AI assistant’s work or trying to understand a project you’ve inherited.

“All tests passed” sounds reassuring. Did anyone test the last day a customer can claim a refund? MeatClutch helps you find the question that matters, check the evidence and decide what to change.

Start with one question. You can use the playbook on your own, with a teammate or with an AI assistant. Nothing to install.

## Two booking routes, one missing check

A 15-year-old can attend a 16+ event with a guardian and verified consent. We deliberately removed the consent check from a copy of our [booking example](examples/booking/README.md). Both the website and the staff tool then accepted the guest without verified consent.

<p align="center">
  <img src="images/booking-tower.svg" width="640" alt="Booking tower diagram. Both routes share one age policy. Skipping consent breaks two tests. The dashed tower proposes restoring the check in that policy and rerunning the tests. MeatClutch is a read-only inspector.">
</p>

**Tower prototype** · The solid tower shows the broken copy. The dashed tower shows a suggestion. In this example MeatClutch only reviews the code. The developer makes the edit and runs the tests.

Use [SIMP-01](playbook/rules/SIMP-01.md#show-me) to decide where the check belongs. Use [TEST-02](playbook/rules/TEST-02.md) to see why both routes can agree and still be wrong.

<details>
<summary>What happened when we restored the check?</summary>

We put <code>&amp;&amp; guest.consentVerified</code> back in [the shared age policy](examples/booking/booking.mjs). Both routes refused the booking without verified consent. All 14 tests passed, including the two that failed in the broken copy.

[Reproduce both results locally](examples/booking/README.md)

</details>

**[Give feedback on the tower](https://github.com/viewyonder/MeatClutch/issues/new?title=Booking%20tower%20feedback)** · At first glance, what did you think MeatClutch had changed? What was unclear?

## Explore the playbook

Choose a situation below to browse **26 questions across nine principles**. **Tell me** gives the idea, **Show me** works through an example and **Convince me** shows how to challenge it.

<details>
<summary><strong>Build something new</strong></summary>

Decide what to build yourself, what to depend on and where to put the rules.

- [Is this new package worth depending on?](playbook/rules/SIMP-02.md)
- [What do I need to check before trusting an imported file?](playbook/rules/IO-01.md)
- [If the trial period changes from 14 days, where should I change it?](playbook/rules/DATA-01.md)
- [How could an order be marked both cancelled and ready to ship?](playbook/rules/DATA-02.md)
- [Do “sent” and “delivered” mean the same thing to everyone here?](playbook/rules/NAME-01.md)
- [Can I change how people use the app without rewriting its business rules?](playbook/rules/ARCH-01.md)
- [Which parts of this module can other teams safely rely on?](playbook/rules/ARCH-02.md)
- [I know which account was requested. How do I know who may see it?](playbook/rules/IO-02.md)
- [Why did we choose this design, and when should we reconsider it?](playbook/rules/DOC-01.md)

</details>

<details>
<summary><strong>Change existing software</strong></summary>

Check a proposed change, look for failure cases and decide what evidence you need before shipping.

- [My assistant says it’s finished. What did it actually check?](playbook/rules/REVIEW-01.md)
- [What should I check before I let an AI reorganise this code?](playbook/rules/TEST-01.md)
- [Could the app and the website agree and both be wrong?](playbook/rules/TEST-02.md)
- [How will we know if this bug comes back?](playbook/rules/TEST-03.md)
- [The payment timed out. Is it safe to try again?](playbook/rules/ERR-01.md)
- [These two calculations look identical. Should they change together?](playbook/rules/SIMP-03.md)
- [Which checks should run automatically, and which still need my judgement?](playbook/rules/CHECK-01.md)
- [Can we stop adding problems without fixing every old one first?](playbook/rules/CHECK-02.md)
- [Can I still trust these instructions after the last change?](playbook/rules/DOC-02.md)

</details>

<details>
<summary><strong>Understand unfamiliar code</strong></summary>

Follow a promise from the README into the code, then trace what happens when things go wrong.

- [How do I get from a promise in the README to the code and test behind it?](playbook/rules/DOC-03.md)
- [When two things go wrong, which one should the user hear about first?](playbook/rules/FLOW-01.md)
- [The complexity checker flagged this code. What is actually hard to understand?](playbook/rules/FLOW-02.md)
- [Would splitting this function make the important steps harder to follow?](playbook/rules/FUNC-01.md)
- [Is this extra step worth it?](playbook/rules/SIMP-01.md)
- [Why does changing the order things start in break the application?](playbook/rules/ARCH-03.md)
- [Who opens this connection and who closes it if startup fails?](playbook/rules/ARCH-04.md)
- [How do I check that the code respects the boundaries in our diagram?](playbook/rules/ARCH-05.md)

</details>

## What a finished review looks like

A checkout change automatically retries a payment after a timeout. Here’s the review comment a developer could write after using [The payment timed out. Is it safe to try again?](playbook/rules/ERR-01.md)

> **Request changes · Prevent a second charge**
>
> The provider recorded the first charge, but the reply never reached checkout. Retrying now could charge the customer twice.
>
> Keep the order pending. Look up the first attempt using its reference before offering another payment.
>
> **Before merging**, simulate a lost reply after the provider accepts the charge. Check that the order shows as paid once we recover the result and that the provider recorded exactly one charge.

## Watch a review in action

An assistant has simplified the refund calculation. Watch a reviewer use two playbook questions to decide whether to ship the change.

![Animated example of a reviewer finding a missing day 14 refund test](demo/refund-review.gif)

<details>
<summary>Read the demo step by step</summary>

1. **Check the promise.** Customers get a full refund up to and including day 14.
2. **Ask [what the assistant checked](playbook/rules/REVIEW-01.md).** It changed `day <= 14` to `day < 14`. The tests covered days 1 and 15. Both pass.
3. **[Work out the expected result independently](playbook/rules/TEST-02.md).** A customer on day 14 should get a refund. The changed comparison refuses it.
4. **Request a fix.** Restore `<=`, add day 14 to the tests and check both the app and website against the promise.

</details>

## Try it on your project

Pick one change you’re considering. Open a question above and write down what would make you accept or reject the change. Save the answer in your issue or pull request.

If you work with an AI assistant, give it the selected rule and the proposed change. Try this prompt.

> Use this rule to review the change. What could go wrong? Show me what the tests actually cover, what remains uncertain and the smallest check that could change my decision. Leave the code untouched.

Want to keep a rule with your code? [Try adopting one rule in a temporary sample hr-app](FIRST-USE.md) before deciding what belongs in your project.

## Documentation

[Playbook](playbook/README.md) · [Nine principles](playbook/PRINCIPLES.md) · [Local guide](GUIDE.md) · [Codex skill](SKILL.md) · [MCP server](MCP.md) · [Install and verify](INSTALL.md) · [Security](SECURITY.md)

<details>
<summary>Build and reproduce a local edition</summary>

### Build a local edition

The local tools target macOS and Linux. The distribution tests use OpenSSL 3 for disposable signatures.

Use Python 3.13 and Bun 1.4.4. Run these commands from this directory. Choose a fresh output path for each build.

```sh
python3 -B tools/test_package.py
python3 -B tools/test_guidance.py
python3 -B tools/test_distribution.py
python3 -B tools/build.py dist
```

Open `dist/site/index.html` directly, or serve the site locally.

```sh
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist/site
```

The website and static API use the exact Markdown from the offline ZIP. Try `/api/v1/0.1.0/catalogue.json` and `/api/v1/0.1.0/rules/ERR-01.md`. The catalogue gives the relative path and SHA-256 fingerprint of each Markdown file.

Read `dist/playbook/QUESTIONS.md` offline. The skill ZIP in `dist/packages` carries no engineering rules. The checksum file detects differences between local builds. It cannot authenticate a publisher. Do not install this draft as an official release.

### Reproduce release packages

From a clean public checkout at the selected commit with Python 3.13.1, use `python3 -B tools/package.py --revision "$(git rev-parse HEAD)" --out rebuilt`. Compare RELEASE, catalogue, four ZIPs, npm tarball, five CycloneDX inventories and SHA256SUMS byte for byte against the independently authenticated files. Signatures and provenance are external evidence. The ordinary draft build uses a different source marker.

</details>

[MeatClutch Source Available Licence 1.1](LICENSING.md) · [Playbook history](playbook/CHANGELOG.md)
