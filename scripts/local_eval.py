#!/usr/bin/env python3
"""Run a local Duck harness eval with common ARC-3 overrides."""

from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path


def run(cmd: list[str], *, cwd: Path, env: dict[str, str]) -> None:
    print(f"+ cwd={cwd} " + " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, env=env, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--duck", default=os.environ.get("DUCK_HARNESS_PATH", "vendor/duck-harness"))
    parser.add_argument("--game", default="", help="One game id, comma list, or empty for config default")
    parser.add_argument("--official", action="store_true", help="Use Duck's official tagged game set")
    parser.add_argument("--passes", type=int, default=1)
    parser.add_argument("--minutes", type=int, default=20, help="Per-game runtime cap")
    parser.add_argument("--experiment-minutes", type=int, default=0, help="Whole-run runtime cap")
    parser.add_argument("--experiment-hours", type=float, default=0.0, help="Whole-run runtime cap")
    parser.add_argument("--concurrency", type=int, default=0)
    parser.add_argument("--run-name", default="")
    parser.add_argument("--experiments-dir", default="", help="Base output directory")
    parser.add_argument("--config", default="", help="Duck config path")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    duck = Path(args.duck).expanduser().resolve()
    inference_dir = duck / "ARC3-Inference"
    makefile = inference_dir / "Makefile"
    if not makefile.exists():
        raise SystemExit(f"Duck ARC3-Inference Makefile not found: {makefile}")

    env = os.environ.copy()
    env["N_PASSES"] = str(args.passes)
    env["MAX_RUNTIME_MINUTES"] = str(args.minutes)
    if args.run_name:
        env["RUN_NAME"] = args.run_name
    if args.experiments_dir:
        env["EXPERIMENTS_DIR"] = str(Path(args.experiments_dir).expanduser().resolve())
    if args.config:
        env["CONFIG_PATH"] = str(Path(args.config).expanduser().resolve())
    if args.concurrency > 0:
        env["CONCURRENT_JOBS"] = str(args.concurrency)
    if args.experiment_minutes > 0:
        env["MAX_EXPERIMENT_RUNTIME_MINUTES"] = str(args.experiment_minutes)
    if args.experiment_hours > 0:
        env["MAX_EXPERIMENT_RUNTIME_HOURS"] = str(args.experiment_hours)

    if args.official:
        env["GAME"] = "[]"
        env["GAME_TAGS"] = "official"
    elif args.game:
        env["GAME"] = args.game

    cmd = ["make", "interactive"]
    if args.dry_run:
        shown = {k: env[k] for k in sorted(env) if k in {
            "CONFIG_PATH",
            "CONCURRENT_JOBS",
            "EXPERIMENTS_DIR",
            "GAME",
            "GAME_TAGS",
            "MAX_EXPERIMENT_RUNTIME_HOURS",
            "MAX_EXPERIMENT_RUNTIME_MINUTES",
            "MAX_RUNTIME_MINUTES",
            "N_PASSES",
            "RUN_NAME",
        }}
        print(f"Would run in {inference_dir}: {' '.join(cmd)}")
        print(shown)
        return 0

    run(cmd, cwd=inference_dir, env=env)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
