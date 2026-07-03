#!/usr/bin/env python3
"""Clone or update Tufa Labs' Duck harness for local ARC-3 evals."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path


DEFAULT_REPO = "https://github.com/Tufalabs/duck-harness"
PINNED_COMMIT = "7652836056c59e044f093e3c13ed7438c814169e"


def run(cmd: list[str], *, cwd: Path | None = None) -> None:
    print("+ " + " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", default="vendor/duck-harness", help="Destination checkout path")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="Duck harness git remote")
    parser.add_argument("--commit", default=PINNED_COMMIT, help="Commit to check out; pass 'main' to track main")
    parser.add_argument("--update", action="store_true", help="Fetch latest remote state before checkout")
    args = parser.parse_args()

    path = Path(args.path).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)

    if not (path / ".git").exists():
        run(["git", "clone", args.repo, str(path)])
    elif args.update:
        run(["git", "fetch", "--all", "--prune"], cwd=path)

    if args.commit and args.commit != "main":
        run(["git", "checkout", args.commit], cwd=path)
    elif args.commit == "main":
        run(["git", "checkout", "main"], cwd=path)
        if args.update:
            run(["git", "pull", "--ff-only"], cwd=path)

    print(f"Duck harness ready: {path}")
    print(f"Next: cd {path / 'ARC3-Inference'} && uv sync --locked")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
