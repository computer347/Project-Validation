"""Every tunable value, path and limit for the Method Ledger.

Standard library only: tools/check_state.py loads this file by path, without
the package installed.
"""

from pathlib import Path

# --- Paths -----------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parents[2]  # repo root (harness/ledger_harness/config.py)
PROJECTS_DIRNAME = "projects"  # folder holding one sub-folder per project
ANALYSIS_DIRNAME = "analysis"  # per-project folder for analysis code; guarded by the spec-first rule
RUNS_DIRNAME = "runs"  # per-project folder for saved run outputs
PROJECT_SPEC_NAME = "SPEC.md"  # per-project research spec holding the pre-registration block
PROJECT_PROGRESS_NAME = "PROGRESS.md"  # per-project progress file holding the run log
VERDICT_NAME = "verdict.yaml"  # per-project verdict written by `ledger verdict`
ANALYSIS_ENTRY = "run.py"  # analysis entry point; must define run(config) -> list of period returns
ANALYSIS_CONFIG = "config.yaml"  # analysis config (signal, params, sample) hashed into the trial id
SCHEMA_FILE = "schema/prereg.schema.json"  # JSON Schema for the pre-registration block (repo-relative)
PROJECT_TEMPLATE_DIR = "templates/project"  # files copied by `ledger new` (repo-relative)
SITE_OUT_DIR = "site/out"  # generated site (repo-relative)

# --- Pre-registration block --------------------------------------------------
PREREG_HEADING = "## Pre-registration (machine-readable)"  # heading above the fenced yaml block in SPEC.md
RUN_LOG_HEADING = "## Run log"  # heading of the run-log table in the project PROGRESS.md

# --- Git / GitHub ------------------------------------------------------------
GIT_REMOTE = "origin"  # remote the spec must be pushed to
GIT_BRANCH = "main"  # branch the spec must be on
GITHUB_REPO = "computer347/Project-Validation"  # owner/name, for the activity API (push times)
GITHUB_REPO_URL = "https://github.com/computer347/Project-Validation"  # link shown on the site
TRIAL_HASH_LEN = 12  # hex characters of the SHA-256 trial hash kept in the run log

# --- Finance pack defaults (a project may override in its pushed pre-registration) ---
MT_MIN_T = 3.0  # multiple_testing: absolute t must exceed max(this, Bonferroni bar)
MT_ALPHA = 0.05  # multiple_testing: family-wise alpha for the Bonferroni bar (two-sided)
PERIODS_PER_YEAR = {"monthly": 12, "weekly": 52, "daily": 252}  # for annualising Sharpe

# --- Site --------------------------------------------------------------------
OWNER_NAME = "Mike"  # the only person who signs verdicts
OWNER_STATEMENT = (  # shown on every site page
    "Every verdict here is signed by Mike alone. There is no independent reviewer."
)
