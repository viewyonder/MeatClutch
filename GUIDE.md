# Working with MeatClutch locally

MeatClutch Source Available Licence 1.1 · See `LICENSE.txt` in this package. [Project source](https://github.com/viewyonder/MeatClutch)

Verify official components before use as described in the release installation guide. Treat rehearsal outputs as unverified. Use Python 3.13 on macOS or Linux. No account is required. Unpack the manager ZIP in its own empty directory. The separate Codex skill ZIP contains the same helper. Neither contains rules.

From the extracted folder containing this guide, set up a short command for the current shell. Choose a disposable project first.

```sh
manager="$PWD/scripts/meatclutch.py"
trial="$(mktemp -d)"
mkdir "$trial/project"
export MEATCLUTCH_HOME="$trial/library"
mc_guidance() { python3 -B "$manager" --project "$trial/project" "$@"; }
```

## Read without adopting

Use the ZIP and its expected SHA-256 from your own build. The checksum detects changed bytes. A checksum supplied beside an unknown download cannot identify its publisher. Optional `--signature FILE --key PUBLIC_PEM` checks a detached rehearsal signature using OpenSSL 3. A key supplied by the person running the tool carries no independent Viewyonder approval.

```sh
mc_guidance import /path/to/meatclutch-playbook-v0.1.0.zip --sha256 EXPECTED_HASH
mc_guidance list
mc_guidance prefer 0.1.0
mc_guidance reference SIMP-01
mc_guidance reference SIMP-01 --directory /path/to/unpacked/playbook
```

Without the environment override the library lives under `~/.meatclutch`. Each version retains the original ZIP. Adding another version leaves your preference alone. To move an unpreferred version out of the library, use `remove 0.1.0 /path/to/new-backup`. Choose another preference first if necessary. Compare two installed editions with `compare 0.1.0 0.2.0 SIMP-01` when available. Explicit `reference SIMP-01 --online 0.1.0` contacts meatclutch.com for the catalogue and that rule without caching either. The server sees the requested ID. No live service is required for local work. A supplied directory is read as local material with unknown origin.

## Own your rules

```sh
mc_guidance adopt SIMP-01 TEST-02
```

Check the edition, files and omissions. Project writes only preview until you repeat the same command with `--apply` and the printed receipt. A changed input needs a fresh preview. Do this for each write below. Use the project root explicitly. Keep other edits out of the directory during a write.

```sh
mc_guidance status
mc_guidance read SIMP-01
mc_guidance customise SIMP-01 /path/to/edited/SIMP-01.md
mc_guidance diff SIMP-01
mc_guidance disable SIMP-01
mc_guidance enable SIMP-01 --saved
```

Only active Markdown in `playbook/rules/` applies. Edit it directly if you prefer. Retain the bold ID line and attribution, describe changes and run `save SIMP-01` to checkpoint your edit. Use `enable SIMP-01 --original` to choose the pinned original explicitly. Disabling does not edit other rules that refer to it.

Review the entire managed `playbook/` directory before adding it to Git. Include the generated overview, index, active rules, originals, saved copies and licences. Saved copies may contain project-specific content. Keep unrelated files elsewhere. The tool never stages Git changes or modifies project instructions. A teammate can read the Markdown without the tool or the personal library.

## Recover and update

Use `restore SIMP-01 --saved SHA256` with a saved fingerprint from status or that rule's history in index.json. Use `--original` instead to restore the baseline. A lost edit with no saved bytes requires Git history or a backup. A fingerprint alone cannot restore it. Missing originals or damaged checkpoints require recovery from a trusted backup.

For an installed newer edition, preview `update 0.2.0`. For each conflict choose `--keep ID` for the local file or `--take ID` for the incoming file. Edit and save a combined result first if needed. Accept a retirement explicitly with `--retire ID`. The previous copy remains in saved history. Disabled choices stay disabled. Added rules stay unselected. If any choice is outstanding, the whole project remains on the existing edition.

After an interrupted swap run `recover` to preview reinstating the previous directory. A newer tree is preserved separately if present. Inspect any leftover hidden staging or preserved directories before committing. Keep backups outside the project for disk loss. Rollback handles interrupted local changes and cannot guarantee recovery after disk damage.

## Codex

Unpack the skill ZIP into an empty skills directory in a disposable Codex home. Check that it contains `meatclutch/SKILL.md`. Ask explicitly, for example “$meatclutch review my change against our active rules” or “$meatclutch use my reference edition to explore SIMP-01 without changing this fork”. Remove or replace only the skill folder to change the assistant integration. The project and personal library remain separate.
