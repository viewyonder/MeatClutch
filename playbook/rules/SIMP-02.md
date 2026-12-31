# Is this new package worth depending on?

Principles · P04

[MeatClutch playbook](../README.md) · Viewyonder

**SIMP-02 · Justify a new runtime dependency**

[Tell me](#tell-me) · [Show me](#show-me) · [Convince me](#convince-me)

## Tell me

Compare what a package saves you today with the work of checking, updating and eventually replacing it. Include the risk of maintaining your own alternative.

## Show me

A shop needs a spreadsheet export. Joining fields with commas looks easy until a product name contains a comma, quotes and a line break. Compare a maintained CSV library with the small writer you would otherwise have to test and support.

### Read the file back

A supplier now sends the same format back for import. For a small file with no header and exactly two fields, compare a simple split with a parser.

| Input | Required result |
| --- | --- |
| `"Li, Jo",E1` | One name containing a comma and one event ID |
| `"Jo ""Jay""",E1` | Keep the quotes around Jay |
| A quoted name spanning two lines | One record with a line break |
| An opening quote with no closing quote | Reject the file |
| `Jo,` | Preserve the empty field, then reject the missing ID |

A split on commas gives three pieces for the first row. A proper alternative must track quotes and record boundaries. Before adding a package, see whether an existing supported reader meets the contract. Put size limits before parsing. Larger files may require streaming and a plan for partially processed records.

## Convince me

Open the output in the receiving application and compare the recovered cells with the input. Check the library’s licence, dependencies and maintenance history. For a fixed internal list of digits a small writer may win. Revisit when someone can enter free text.

The original bounded import experiment compared eight cases including Windows line endings and uneven rows. Splitting met two expectations and the parser met eight. The isolated minified builds weighed 89 and 30,867 bytes respectively. Those historical numbers do not predict your application's download size or memory cost.

Read the manifest for direct dependencies and the lockfile for the packages they bring. Declare a library directly if relying on its API. Inspect what the deployment actually ships, including browser code, optional packages and development imports. A version-only change can replace the indirect dependencies. Review compatibility, licence, maintenance, known issues and replacement cost in proportion to exposure. Rerun the same cases on upgrades.

For one lookup in a small team, a built-in search may already suffice. Before replacing repeated searches with a map, check duplicate IDs. Finding the first match differs from keeping the last value for a key.

### If you change or remove this rule

A blanket ban can leave you maintaining a fragile parser. A blanket approval can make a rarely used feature expensive to ship. Keep the smallest failing example and a named owner for upgrades.

### Where to look next

[IO-01](IO-01.md) · [SIMP-01](SIMP-01.md) · [CHECK-01](CHECK-01.md)

[Back to the playbook](../README.md)

---

[MeatClutch](https://github.com/viewyonder/MeatClutch) · Viewyonder · Edition 0.1.0 · [MeatClutch Source Available Licence 1.1](../LICENSES/MeatClutch-1.1.txt).
