#!/usr/bin/env python3
"""Running out of GitHub's hourly quota is not the same as a repo being gone:

1. it goes through gh_ok and repo_info as OutOfQuota, not as "does not exist"
2. a real 404 is still "does not exist"
"""
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import generate_klondike_data as g  # noqa: E402


def answer(stderr):
    g.subprocess = SimpleNamespace(run=lambda *a, **k: SimpleNamespace(returncode=1, stdout="", stderr=stderr, args=a),
                                   CalledProcessError=g.subprocess.CalledProcessError)
    g.time = SimpleNamespace(sleep=lambda s: None)


def test_out_of_quota():
    answer("gh: API rate limit exceeded for user ID 1 (HTTP 403)")
    for ask in (lambda: g.gh_ok("api", "x"), lambda: g.repo_info("o/r"), lambda: g.fetch_file("o/r", "setup.py")):
        try:
            ask()
        except g.OutOfQuota:
            continue
        raise AssertionError("out of quota was taken for something that does not exist")


def test_not_found():
    answer("gh: Not Found (HTTP 404)")
    assert g.repo_info("o/r") is None and g.fetch_file("o/r", "setup.py") is None


if __name__ == "__main__":
    test_out_of_quota()
    test_not_found()
    print("ok")
