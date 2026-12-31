# Read the playbook over MCP

MeatClutch Source Available Licence 1.1 · See `LICENSE.txt` in this package. [Project source](https://github.com/viewyonder/MeatClutch)

Run the local server with Python 3.13. After verifying the release, supply the playbook ZIP and its SHA-256 from the authenticated list. Use the absolute paths in your MCP client's standard input/output configuration.

```sh
python3 -I -B /path/to/meatclutch-mcp/scripts/mcp.py --archive /path/to/book.zip EXPECTED_SHA256
```

Repeat the archive option to load additional editions. The server checks the supplied hashes and internal rule inventory at startup. Its caller is responsible for authenticating the expected hashes. Drafts carry no publisher verification.

- Read `meatclutch://0.1.0/catalogue`, `meatclutch://0.1.0/rules/SIMP-01` or `meatclutch://history/SIMP-01`.
- Call `list_rules` with a version and optional principle, `consult` with a version and id, or `compare` with from, to and id. Use version strings without a leading v.
- History covers only loaded editions. A difference shows what changed. It cannot establish intent.

The server reads explicitly supplied archives at startup. Requests cannot supply paths, fetch URLs or change project guidance. No project folder, account or network connection is needed. Retrieved examples are reading material.
