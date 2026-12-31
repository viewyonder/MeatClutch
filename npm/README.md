# MeatClutch installer

MeatClutch Source Available Licence 1.1 · See `LICENSE.txt` in this package. [Project source](https://github.com/viewyonder/MeatClutch)

Verify a complete local release bundle and install individual components into a directory you choose. Use Python 3.13, OpenSSL 3, Node 22 or newer and a GitHub CLI supporting offline artifact verification. There are no npm runtime dependencies or installation hooks.

Run `meatclutch --help` and `meatclutch install --help`. Pin the exact package version. Running an installer already trusts it. Prefer verifying the tarball with an independently obtained verifier before running it. Follow the release's INSTALL.md for verification, preview, recovery and removal. A rehearsal skips GitHub evidence and must never be used for production.
