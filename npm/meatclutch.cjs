#!/usr/bin/env node
const { spawnSync } = require("node:child_process");
const { join } = require("node:path");
const result = spawnSync("python3", ["-I", "-B", join(__dirname, "../scripts/release.py"), ...process.argv.slice(2)], {
  stdio: "inherit", shell: false
});
if (result.error) console.error("Python 3.13 is required:", result.error.message);
process.exitCode = result.status ?? 1;
