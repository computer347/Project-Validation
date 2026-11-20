"""SPEC criterion 3: analysis code may exist only after the commit that first
added the project's pre-registration block is on origin/main and earlier than
the first commit touching analysis/. Expected outcomes come from the spec."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SLUG = "toy"
PREREG = "## Pre-registration (machine-readable)\n\n```yaml\nslug: toy\n```\n"


def sh(cwd, *args):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True).stdout


@pytest.fixture
def repo(tmp_path):
    origin = tmp_path / "origin.git"
    sh(tmp_path, "git", "init", "-q", "--bare", "-b", "main", str(origin))
    work = tmp_path / "work"
    sh(tmp_path, "git", "clone", "-q", str(origin), str(work))
    for cmd in (["user.name", "t"], ["user.email", "t@example.invalid"], ["core.hooksPath", "/dev/null"]):
        sh(work, "git", "config", *cmd)
    (work / "tools").mkdir()
    shutil.copy(REPO / "tools" / "check_state.py", work / "tools" / "check_state.py")
    cfg = work / "harness" / "ledger_harness"
    cfg.mkdir(parents=True)
    shutil.copy(REPO / "harness" / "ledger_harness" / "config.py", cfg / "config.py")
    (work / "SPEC.md").write_text("# SPEC: t\n\n**Tier:** Demo\n")
    (work / "PROGRESS.md").write_text("# PROGRESS: t\n\n**Tier:** Demo\n**Phase:** 1\n**Next step:** x\n\n## Core gate\n### All tiers\n")
    (work / "BACKLOG.md").write_text("# BACKLOG\n")
    sh(work, "git", "add", "-A")
    sh(work, "git", "commit", "-q", "-m", "base")
    sh(work, "git", "push", "-q", "origin", "main")
    return work


def project(work):
    p = work / "projects" / SLUG
    (p / "analysis").mkdir(parents=True, exist_ok=True)
    return p


def check(work, *extra):
    r = subprocess.run(
        [sys.executable, "tools/check_state.py", *extra], cwd=work, capture_output=True, text=True
    )
    return r.returncode, r.stdout


def commit(work, msg):
    sh(work, "git", "add", "-A")
    sh(work, "git", "commit", "-q", "-m", msg)


def test_no_projects_passes(repo):
    code, out = check(repo)
    assert code == 0, out


def test_analysis_with_uncommitted_spec_fails(repo):
    p = project(repo)
    (p / "SPEC.md").write_text(PREREG)
    (p / "analysis" / "run.py").write_text("x = 1\n")
    code, out = check(repo)
    assert code == 1
    assert "projects/toy" in out and "not committed" in out


def test_analysis_with_spec_committed_not_pushed_fails(repo):
    p = project(repo)
    (p / "SPEC.md").write_text(PREREG)
    commit(repo, "spec")
    (p / "analysis" / "run.py").write_text("x = 1\n")
    code, out = check(repo)
    assert code == 1
    assert "projects/toy" in out and "not pushed" in out


def test_spec_pushed_then_analysis_passes(repo):
    p = project(repo)
    (p / "SPEC.md").write_text(PREREG)
    commit(repo, "spec")
    sh(repo, "git", "push", "-q", "origin", "main")
    (p / "analysis" / "run.py").write_text("x = 1\n")
    commit(repo, "analysis")
    code, out = check(repo)
    assert code == 0, out


def test_spec_and_analysis_in_same_commit_fails(repo):
    p = project(repo)
    (p / "SPEC.md").write_text(PREREG)
    (p / "analysis" / "run.py").write_text("x = 1\n")
    commit(repo, "both at once")
    sh(repo, "git", "push", "-q", "origin", "main")
    code, out = check(repo)
    assert code == 1
    assert "projects/toy" in out and "same commit" in out


def test_spec_without_prereg_block_fails(repo):
    p = project(repo)
    (p / "SPEC.md").write_text("# SPEC: toy\n\nno block yet\n")
    commit(repo, "spec without block")
    sh(repo, "git", "push", "-q", "origin", "main")
    (p / "analysis" / "run.py").write_text("x = 1\n")
    code, out = check(repo)
    assert code == 1
    assert "projects/toy" in out and "pre-registration block" in out


def test_pre_commit_blocks_staged_analysis_before_push(repo):
    p = project(repo)
    (p / "SPEC.md").write_text(PREREG)
    commit(repo, "spec")
    (p / "analysis" / "run.py").write_text("x = 1\n")
    sh(repo, "git", "add", "-A")
    code, out = check(repo, "--pre-commit")
    assert code == 1
    assert "not pushed" in out


def test_pre_commit_allows_project_analysis_without_root_progress(repo):
    # Project files are the project's own record; the ledger's root PROGRESS.md
    # rule applies only to the ledger's code.
    p = project(repo)
    (p / "SPEC.md").write_text(PREREG)
    commit(repo, "spec")
    sh(repo, "git", "push", "-q", "origin", "main")
    (p / "analysis" / "run.py").write_text("x = 1\n")
    sh(repo, "git", "add", "-A")
    code, out = check(repo, "--pre-commit")
    assert code == 0, out


def test_no_message_suggests_no_verify(repo):
    (repo / "tool.py").write_text("x = 1\n")
    sh(repo, "git", "add", "-A")
    code, out = check(repo, "--pre-commit")
    assert code == 1
    assert "--no-verify" not in out


def test_spec_first_errors_never_suggest_no_verify(repo):
    p = project(repo)
    (p / "SPEC.md").write_text(PREREG)
    (p / "analysis" / "run.py").write_text("x = 1\n")
    code, out = check(repo)
    assert code == 1
    assert "--no-verify" not in out
