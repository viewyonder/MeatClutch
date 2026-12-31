# Try MeatClutch in a sample hr-app

You’re adding a staff import. A teammate proposes splitting each line at commas. Another wants a new dependency. What would you approve?

Everything here uses invented records. Start with the Markdown in this repository. You can finish the decision without installing anything or using an AI assistant.

## 1. Make a decision

The supplier promises two fields per record, a display name and a team code. A name can contain a comma.

```csv
Rae,ENG
"Lee, Sam",OPS
```

Write down your first choice. Open [Is this new package worth depending on?](playbook/rules/SIMP-02.md) and try the three sections in order.

- **Tell me** — What would you have to maintain yourself?
- **Show me** — Count the fields a simple split would produce for the second row.
- **Convince me** — What evidence would justify adding a dependency?

If you have Python 3, run this small experiment in a terminal.

```sh
python3 - <<'PY'
import csv
row = '"Lee, Sam",OPS'
print("Split", row.split(","))
print("CSV", next(csv.reader([row], strict=True)))
PY
```

The split gives three pieces. The CSV reader gives two fields and keeps `Lee, Sam` together. That rules out the simple split for this file. It leaves open which parser to use.

Write one sentence you could put in a code review. For example, “Use Python’s built-in CSV reader for this import. Keep the quoted name as a regression test and reconsider a dependency if the supplier introduces a format our reader cannot handle.”

**You can stop here.** You have a decision, a test case and a reason to revisit the decision. Reading a rule leaves your project unchanged.

## 2. Try adopting just this rule

Use a fresh macOS or Linux terminal with Python 3.13. Start in the folder containing this file and `tools/`. Run the blocks in order in the same terminal. This creates a temporary library and an empty sample project. Leave your real hr-app closed.

```sh
python3 --version
trial="$(mktemp -d)" && mkdir "$trial/hr-app"
printf 'Trial folder: %s\n' "$trial"
manager="$PWD/scripts/meatclutch.py"
mc_trial() {
  python3 -B "$manager" --home "$trial/library" --project "$trial/hr-app" "$@"
}
mc_trial list
```

Expect `No local editions.` If setup fails, stop and check the working directory and Python version.

Build a local copy, import it into the temporary library and choose a reference edition. The checksum checks the local file. This exercise cannot verify a publisher. See [installation and verification](INSTALL.md) for signed downloads.

```sh
python3 -B tools/package.py --out "$trial/packages"
book="$trial/packages/meatclutch-playbook-v0.1.0.zip"
checksum="$(awk '$2 == "meatclutch-playbook-v0.1.0.zip" {print $1}' "$trial/packages/SHA256SUMS")"
mc_trial import "$book" --sha256 "$checksum"
mc_trial prefer 0.1.0
mc_trial reference SIMP-02
mc_trial adopt SIMP-02
test ! -e "$trial/hr-app/playbook" && echo "Project still empty"
```

Look for the same question you read earlier, then `Preview only`, a list of proposed files and `Project still empty`. Check that the only active rule proposed is `playbook/rules/SIMP-02.md`.

To accept, copy the 64-character value after `Repeat with --apply` into the command below in place of `RECEIPT`. If files change, run the preview again.

```sh
mc_trial adopt SIMP-02 --apply RECEIPT
mc_trial status
mc_trial read SIMP-02
```

Check that `SIMP-02` is active, `modified` is false and the other 25 rules are unselected. Open the printed trial folder and inspect `hr-app/playbook/`. It contains the active rule, its original, an index and the licence. Links to other rules do not activate them.

## 3. Check that the project owns its copy

Add the decision to the sample project. Run this block once.

```sh
printf '\n## Local decision · %s\n\nUnofficial hr-app adaptation. Keep a quoted name in the CSV regression tests.\n' "$(date +%F)" >> "$trial/hr-app/playbook/rules/SIMP-02.md"
mc_trial diff SIMP-02
mc_trial status
mc_trial reference SIMP-02
```

The diff should show your added lines. Status should now report `modified` as true. The library reference should still end with the original attribution. You can now explain what came from MeatClutch and what your team decided.

To keep experimenting, see [saving, disabling and recovering rules](GUIDE.md). To finish, close the terminal and move only the trial folder printed in step 2 to the Trash. You can start again with a fresh terminal and a new temporary folder.
