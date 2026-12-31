# Can either route skip consent?

[Design B in SIMP-01](../../playbook/rules/SIMP-01.md#show-me) puts the decision in [one function](booking.mjs). This small JavaScript example exposes it through two entry points. The [tests](booking.test.mjs) check each against the expected outcome, including refusal order. They leave you free to inline the age check or give it a name.

From the repository root with Node.js 22 or later, run the following command. No packages or assistant are required.

```sh
node --test examples/booking/booking.test.mjs
```

All 14 cases should pass. To see the tests catch a mistake, copy the two `.mjs` files into a temporary directory. In that copy, remove `&& guest.consentVerified` from the shared function and run `node --test booking.test.mjs` there. Both “unverified consent” cases should fail. Checking only that the routes agree would miss this bug.

In your own project, import the actual entry points and use your usual test runner. This example covers eligibility only. It makes no reservation and tests no network or storage code.
