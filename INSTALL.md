# Install and verify MeatClutch

Choose the standalone playbook to read offline. Choose the skill for Codex, the manager for project operations without Codex, or the MCP server for read-only access. Installing a component never adopts a rule.

## Before you begin

Use an independently trusted copy of the verifier from the reviewed source. Inspect the release workflow and compare a clean rebuild if practical. On macOS or Linux you need Python 3.13, OpenSSL 3 and a GitHub CLI with release verification and offline attestation support. Check the exact public commit, Viewyonder public PEM fingerprint and Sigstore trusted root through independent trusted channels. Stop if these are unavailable, changed unexpectedly or revoked.

For the first download use the trusted source checkout. Set COMMIT, KEY, PIN and ROOT to the reviewed public commit, public PEM path, SHA-256 of those PEM bytes and trusted root path. Use a new folder for the bundle.

```sh
python3 -I -B scripts/release.py fetch ./bundle --commit "$COMMIT" --key "$KEY" --fingerprint "$PIN" --trusted-root "$ROOT"
```

This explicitly contacts GitHub. It checks the immutable release, tag and assets and validates the downloaded bundle. Alternatively, obtain the complete set of release assets in an empty directory. Keep your trust inputs outside it. For offline verification run the following.

```sh
python3 -I -B scripts/release.py verify ./bundle --commit "$COMMIT" --key "$KEY" --fingerprint "$PIN" --trusted-root "$ROOT"
```

Offline evidence cannot tell you whether a later release or a new revocation exists. Check freshness separately. A working checksum by itself provides no publisher identity.

## Install one component

Choose an existing directory you control. Use a fresh destination on upgrades. The first command previews the exact component. Repeat it with the printed receipt after reviewing the path.

```sh
python3 -I -B scripts/release.py install ./bundle playbook --into . --commit "$COMMIT" --key "$KEY" --fingerprint "$PIN" --trusted-root "$ROOT"
```

Open playbook/QUESTIONS.md. For the other components substitute skill, manager or mcp. For Codex choose a skills directory as the destination. Review GUIDE.md before choosing project rules. MCP.md explains how to pass the retained verified ZIP and expected hash to the server.

## npm option

Running npx already trusts the installer. After the independent check above, use the verified tarball offline with Node 22 or newer and npm 11. The package has no installation hooks. Use the same arguments as the Python command.

```sh
npx --offline --yes --ignore-scripts --package ./bundle/meatclutch-installer-v0.1.0.tgz -- meatclutch --version
```

Replace the final version flag with the verify or install command and its arguments. Keep the installer and target edition pinned separately. This installer accepts only edition 0.1.0.

## Change or remove a component

Keep the previous folder and evidence until the new installation works. Compare local edits before switching. Move the old component aside to remove it and put it back to roll back. Leave project agreements and reference libraries intact. If verification fails, keep the last trusted copy and investigate. Never use a rehearsal as an official release.
