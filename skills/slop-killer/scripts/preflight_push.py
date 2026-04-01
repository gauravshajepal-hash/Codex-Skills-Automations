from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, capture_output=True, text=True, check=False)


def _git(*args: str) -> subprocess.CompletedProcess[str]:
    return _run("git", *args)


def _out(result: subprocess.CompletedProcess[str]) -> str:
    return (result.stdout or "").strip()


def main() -> int:
    repo = _git("rev-parse", "--show-toplevel")
    if repo.returncode != 0:
        print(json.dumps({"ok": False, "error": "not a git repository"}))
        return 1

    root = Path(_out(repo))
    branch_result = _git("symbolic-ref", "--quiet", "--short", "HEAD")
    branch = _out(branch_result) if branch_result.returncode == 0 else ""

    origin_result = _git("remote", "get-url", "origin")
    origin_url = _out(origin_result) if origin_result.returncode == 0 else ""

    status_result = _git("status", "--short")
    status_lines = [line for line in _out(status_result).splitlines() if line.strip()]

    upstream_result = _git("rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    upstream = _out(upstream_result) if upstream_result.returncode == 0 else ""

    verify_origin = _git("ls-remote", "--heads", "origin") if origin_url else None
    origin_reachable = bool(verify_origin and verify_origin.returncode == 0)

    payload = {
        "ok": True,
        "repo_root": str(root),
        "branch": branch,
        "detached_head": not bool(branch),
        "origin_url": origin_url,
        "has_origin": bool(origin_url),
        "github_like_remote": "github" in origin_url.lower(),
        "origin_reachable": origin_reachable,
        "upstream": upstream,
        "clean_worktree": not status_lines,
        "status_lines": status_lines,
    }
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
