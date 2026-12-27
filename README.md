# MeatClutch by Viewyonder

Develop software with understanding. Read the [playbook](playbook/README.md) or browse [individual rules](playbook/rules). Explore 26 questions, the optional Codex skill, the static website and the [read-only MCP server](MCP.md). [Install and verify](INSTALL.md) a published edition or [report a security concern](SECURITY.md).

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
