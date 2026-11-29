#!/usr/bin/env python3
"""Detect a Decision Record numbered before merge (DR-0095, DR-0102, issue #86).

The rule those records enact: draft as ``DR-pending-<slug>.md`` and take the
real number once, at merge, from ``origin/main``'s register. The number is
therefore never legitimately present on a branch that is not on ``main``.

The test is the *presence of the filename on the base ref*, not any mention of
a number: citations of existing DRs are everywhere in this repository and must
never trip it. A ``DR-nnnn-*.md`` file in the working tree that ``origin/main``
does not carry is a number taken early, with one exception (issue #205):
the merge-time numbering itself. The commit that assigns the number is on the
pull request before it reaches ``main``, and CI runs there, so a numbered file
is accepted when **both** hold:

- its number continues the base's sequence: the branch's new numbers are
  exactly the next free ones after the highest on the base, with no gap;
- the branch's register (``docs/decision-records/README.md``) has its row.

A number taken while drafting still fails: either it has no register row yet,
or another merge took that number meanwhile, so it is no longer the next one.

Scope: DR filenames only. CDR-P3-nn numbers live inside working papers, not in
filenames, and are not checked here.

Exit status is 1 when any such file is found, 2 when the base cannot be
fetched or read.

Usage: python3 docs/decision-records/check_numbering.py [--base REF] [--no-fetch]
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

DR_GLOB = "DR-[0-9][0-9][0-9][0-9]-*.md"
DR_NAME = re.compile(r"DR-(\d{4})-[^/]*\.md$")


def git(*args, cwd=None, check=True):
    return subprocess.run(["git", *args], cwd=cwd, check=check,
                          capture_output=True, text=True)


class BaseUnreadable(Exception):
    """The base ref, or its decision-records directory, could not be read."""


def _number(path):
    """The DR number in a filename, or None if it is not a numbered DR."""
    m = DR_NAME.search(path)
    return int(m.group(1)) if m else None


def unmerged_numbered(repo, base="origin/main"):
    """Return repo-relative paths of numbered DR files taken before merge.

    A numbered DR file absent from `base` is reported unless it is the
    merge-time numbering: the branch's new numbers run on, without a gap,
    from the highest number on `base`, and each has a row in the branch's
    register. Parameters: `repo`, a path inside the working tree; `base`, the
    ref the branch merges into. Returns a sorted list (empty when clean).
    Raises `BaseUnreadable` if `base` has no readable decision-records tree,
    and `subprocess.CalledProcessError` if `repo` is not a git work tree.
    """
    root = Path(git("rev-parse", "--show-toplevel", cwd=repo).stdout.strip())
    tree = git("ls-tree", "--name-only", f"{base}:docs/decision-records",
               cwd=root, check=False)
    if tree.returncode != 0:
        # An unreadable base must not read as an empty one: that would let
        # every numbered file pass as "the next free number".
        raise BaseUnreadable(f"cannot read {base}:docs/decision-records: "
                             f"{tree.stderr.strip()}")
    listed = tree.stdout.split()
    base_max = max((n for n in map(_number, listed) if n is not None), default=0)
    register = root / "docs" / "decision-records" / "README.md"
    rows = register.read_text(encoding="utf-8") if register.exists() else ""
    new = []
    for f in sorted((root / "docs" / "decision-records").glob(DR_GLOB)):
        rel = f.relative_to(root).as_posix()
        if git("cat-file", "-e", f"{base}:{rel}", cwd=root, check=False).returncode != 0:
            new.append((_number(rel), rel))
    found = []
    expected = base_max + 1
    for n, rel in sorted(new):
        has_row = f"| [DR-{n:04d}](" in rows
        if n == expected and has_row:
            expected += 1   # merge-time numbering: accepted (issue #205)
        else:
            found.append(rel)
    return sorted(found)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--no-fetch", action="store_true",
                    help="skip `git fetch origin` (offline; base ref may be stale)")
    args = ap.parse_args(argv)
    if not args.no_fetch:
        remote, _, branch = args.base.partition("/")
        r = git("fetch", remote, branch, "-q", check=False)
        if r.returncode != 0:
            print(f"ERROR: could not fetch {args.base}: {r.stderr.strip()}", file=sys.stderr)
            return 2
    try:
        bad = unmerged_numbered(".", args.base)
    except BaseUnreadable as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    for f in bad:
        print(f"UNMERGED NUMBERED DR: {f} -- rename to DR-pending-<slug>.md; "
              "the number is assigned at merge (DR-0095, DR-0102), as the next "
              "free number with its register row in the same commit")
    if not bad:
        print(f"0 unmerged numbered DR file(s) against {args.base}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
