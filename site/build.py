"""Build the ledger site: `uv run python site/build.py` (same as `uv run ledger build-site`)."""
import sys

from ledger_harness.cli import main

sys.exit(main(["build-site"]))
