"""Build an isolated, unsigned local edition. Never publish from this command."""
from pathlib import Path
import argparse
import shutil
import subprocess
import zipfile

import package


def build(out):
    out.mkdir()
    packages = out / "packages"
    package.build(packages, "UNPUBLISHED")
    archive = next(packages.glob("meatclutch-playbook-*.zip"))
    with zipfile.ZipFile(archive) as book:
        book.extractall(out)
    site = out / "site"
    subprocess.run(["bun", package.ROOT / "site/build.mjs", out / "playbook", site], check=True)
    shutil.copyfile(archive, site / "playbook.zip")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    build(cli.parse_args().destination.absolute())
