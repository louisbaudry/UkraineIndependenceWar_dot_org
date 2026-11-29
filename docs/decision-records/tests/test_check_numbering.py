#!/usr/bin/env python3
"""Tests for docs/decision-records/check_numbering.py (issue #86).

Real git repositories in a temp dir (an origin plus a clone), no mocks.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_numbering as cn  # noqa: E402

fails = 0


def check(req, name, cond):
    global fails
    print(f"{'PASS' if cond else 'FAIL'} [{req}] {name}")
    fails += 0 if cond else 1


def sh(*a, cwd):
    subprocess.run(a, cwd=cwd, check=True, capture_output=True)


with tempfile.TemporaryDirectory() as t:
    origin, work = Path(t, "origin"), Path(t, "work")
    sh("git", "init", "-q", "-b", "main", str(origin), cwd=t)
    dr = origin / "docs" / "decision-records"
    dr.mkdir(parents=True)
    (dr / "DR-0001-first.md").write_text("# DR-0001\n")
    for k, v in (("user.email", "t@example.org"), ("user.name", "t")):
        sh("git", "config", k, v, cwd=origin)
    sh("git", "add", "-A", cwd=origin)
    sh("git", "commit", "-qm", "init", cwd=origin)
    sh("git", "clone", "-q", str(origin), str(work), cwd=t)
    wdr = work / "docs" / "decision-records"

    check("DR-0102", "clean checkout of main reports nothing",
          cn.unmerged_numbered(work) == [])

    (wdr / "DR-pending-topic.md").write_text("Cites DR-0001, DR-0093, DR-0199 in prose.\n")
    check("DR-0102", "pending-named draft citing numbers in prose is not flagged",
          cn.unmerged_numbered(work) == [])

    (wdr / "DR-pending-topic.md").rename(wdr / "DR-0199-topic.md")
    check("DR-0102", "numbered file absent from origin/main is flagged",
          cn.unmerged_numbered(work) == ["docs/decision-records/DR-0199-topic.md"])
    script = Path(cn.__file__)
    rc = subprocess.run([sys.executable, str(script)], cwd=work,
                        capture_output=True).returncode
    check("DR-0102", "CLI (with real fetch) exits 1 on the breach", rc == 1)

    (wdr / "DR-0199-topic.md").rename(wdr / "DR-pending-topic.md")
    check("DR-0102", "renaming back to pending clears the finding",
          cn.unmerged_numbered(work) == [])
    rc = subprocess.run([sys.executable, str(script)], cwd=work,
                        capture_output=True).returncode
    check("DR-0102", "CLI exits 0 once drafted correctly", rc == 0)

    # Issue #205: the merge-time numbering commit itself must pass.
    reg = wdr / "README.md"
    def row(n):
        return f"| [DR-{n:04d}](DR-{n:04d}-topic.md) | t | t | Approved | 2026-11-29 |\n"
    (wdr / "DR-pending-topic.md").rename(wdr / "DR-0002-topic.md")
    check("#205", "next free number without a register row is flagged",
          cn.unmerged_numbered(work) == ["docs/decision-records/DR-0002-topic.md"])
    reg.write_text(row(2))
    check("#205", "next free number with its register row is accepted",
          cn.unmerged_numbered(work) == [])
    rc = subprocess.run([sys.executable, str(script)], cwd=work,
                        capture_output=True).returncode
    check("#205", "CLI exits 0 on merge-time numbering", rc == 0)
    (wdr / "DR-0003-other.md").write_text("# DR-0003\n")
    reg.write_text(row(2) + row(3))
    check("#205", "two consecutive merge-time numbers are both accepted",
          cn.unmerged_numbered(work) == [])
    (wdr / "DR-0003-other.md").rename(wdr / "DR-0004-other.md")
    reg.write_text(row(2) + row(4))
    check("#205", "a gap after the base's highest number is flagged",
          cn.unmerged_numbered(work) == ["docs/decision-records/DR-0004-other.md"])
    (wdr / "DR-0004-other.md").unlink()
    (dr / "DR-0002-taken.md").write_text("# DR-0002\n")
    sh("git", "add", "-A", cwd=origin)
    sh("git", "commit", "-qm", "another branch took DR-0002", cwd=origin)
    sh("git", "fetch", "-q", "origin", cwd=work)
    check("#205", "a number another merge took meanwhile is flagged",
          cn.unmerged_numbered(work) == ["docs/decision-records/DR-0002-topic.md"])

    rc = subprocess.run([sys.executable, str(script), "--no-fetch", "--base",
                         "refs/heads/no-such-base"], cwd=work,
                        capture_output=True).returncode
    check("#205", "an unreadable base is an error (exit 2), not an empty base", rc == 2)

print("FAILED" if fails else "ALL PASSED")
sys.exit(1 if fails else 0)
