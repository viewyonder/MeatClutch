# MeatClutch by Viewyonder

Develop software with understanding. Read the [playbook](playbook/README.md) or browse [individual rules](playbook/rules). Explore 26 questions, the optional Codex skill, the static website and the [read-only MCP server](MCP.md). [Install and verify](INSTALL.md) a published edition or [report a security concern](SECURITY.md).

## Two booking routes, one missing check

A 15-year-old can attend a 16+ event with a guardian and verified consent. We deliberately removed the consent check from a copy of our [booking example](examples/booking/README.md). Both the website and the staff tool then accepted the guest without verified consent.

<p align="center">
  <img src="images/booking-tower.svg" width="640" alt="Booking tower diagram. Both routes share one age policy. Skipping consent breaks two tests. The dashed tower proposes restoring the check in that policy and rerunning the tests. MeatClutch is a read-only inspector.">
</p>

**[Tower prototype](ROADMAP.md#see-the-review-at-a-glance)** · This illustration previews v0.2.0. The current skill gives advice on request. It leaves the code and test runs to you.

<details>
<summary>What happened when we restored the check?</summary>

We put <code>&amp;&amp; guest.consentVerified</code> back in [the shared age policy](examples/booking/booking.mjs). Both routes refused the booking without verified consent. All 14 tests passed, including the two that failed in the broken copy.

[Reproduce both results locally](examples/booking/README.md)

</details>

**[Give feedback on the tower](https://github.com/viewyonder/MeatClutch/issues/new?title=Booking%20tower%20feedback)** · At first glance, what did you think MeatClutch had changed? What was unclear?

## Try the personal library and project tools

Read [the local guide](GUIDE.md) for offline exploration, project selection, editing, disabling, recovery and updates. Use the standalone manager or the same helper in the separate skill. The current rehearsal targets macOS and Linux with Python 3.13 and OpenSSL 3 for the disposable signature test.

## Build a local edition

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

## Reproduce release packages

From a clean public checkout at the selected commit with Python 3.13.1, use `python3 -B tools/package.py --revision "$(git rev-parse HEAD)" --out rebuilt`. Compare RELEASE, catalogue, four ZIPs, npm tarball, five CycloneDX inventories and SHA256SUMS byte for byte against the independently authenticated files. Signatures and provenance are external evidence. The ordinary draft build uses a different source marker.

[Licences](LICENSING.md) · [Playbook history](playbook/CHANGELOG.md)
