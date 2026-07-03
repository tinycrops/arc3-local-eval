#!/usr/bin/env python3
"""Summarize Duck/TAAF run outputs."""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean


FINISHED_RE = re.compile(
    r"\[finished\]\s+(?P<game>[a-z0-9]+-[a-f0-9]+)\s+"
    r"state=(?P<state>\S+)\s+level=(?P<level>\d+)/(?P<levels>\d+)\s+"
    r"score=(?P<score>[0-9.]+)\s+actions=(?P<actions>\d+)\s+tokens=(?P<tokens>\d+)"
)


def rows_from_viewer(run_dir: Path) -> list[dict]:
    rows: list[dict] = []
    for path in sorted((run_dir / "artifacts").glob("*_viewer_data.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        last = data.get("lastEvent") or {}
        rows.append(
            {
                "game": data.get("game_id") or "",
                "pass": data.get("pass_index"),
                "levels": int(data.get("levels_completed") or 0),
                "score": float(last.get("score") or data.get("levels_completed") or 0),
                "actions": int(last.get("action_num") or 0),
                "status": data.get("status") or "",
                "source": str(path),
            }
        )
    return rows


def rows_from_stdout(run_dir: Path) -> list[dict]:
    log = run_dir / "stdout.log"
    if not log.exists():
        return []
    rows: list[dict] = []
    for match in FINISHED_RE.finditer(log.read_text(encoding="utf-8", errors="replace")):
        rows.append(
            {
                "game": match.group("game"),
                "levels": int(match.group("level")),
                "score": float(match.group("score")),
                "actions": int(match.group("actions")),
                "tokens": int(match.group("tokens")),
                "status": match.group("state"),
                "source": str(log),
            }
        )
    return rows


def print_score_file_summary(run_dir: Path) -> bool:
    path = run_dir / "score.json"
    if not path.exists():
        return False
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False

    games = data.get("games")
    if not isinstance(games, dict) or not games:
        return False

    run_score = data.get("score")
    print("score file: score.json")
    if isinstance(run_score, (int, float)):
        print(f"official-style score: {float(run_score):.4f}")
    print(f"games: {len(games)}")
    print()
    print("per-game:")
    for game, payload in sorted(
        games.items(),
        key=lambda item: (-float(item[1].get("score") or 0), item[0]),
    ):
        score = float(payload.get("score") or 0)
        trial_scores = payload.get("trial_scores") or payload.get("seed_scores") or {}
        max_score = max((float(value) for value in trial_scores.values()), default=score)
        print(
            f"  {game}: "
            f"score={score:.3f} "
            f"max_trial={max_score:.3f} "
            f"trials={payload.get('trial_count') or payload.get('seed_count') or len(trial_scores)}"
        )
    return True


def print_summary(rows: list[dict]) -> None:
    if not rows:
        print("No run rows found.")
        return
    by_game: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_game[str(row["game"])].append(row)

    print(f"runs: {len(rows)}")
    print(f"games: {len(by_game)}")
    print(f"mean score: {mean(float(r['score']) for r in rows):.4f}")
    print(f"mean levels: {mean(float(r['levels']) for r in rows):.4f}")
    print()
    print("per-game:")
    for game, game_rows in sorted(
        by_game.items(),
        key=lambda item: (-mean(float(r["score"]) for r in item[1]), item[0]),
    ):
        print(
            f"  {game}: "
            f"mean_score={mean(float(r['score']) for r in game_rows):.3f} "
            f"max_score={max(float(r['score']) for r in game_rows):.3f} "
            f"mean_levels={mean(float(r['levels']) for r in game_rows):.2f} "
            f"mean_actions={mean(float(r['actions']) for r in game_rows):.1f} "
            f"n={len(game_rows)}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", help="Duck/TAAF run directory")
    parser.add_argument("--stdout", action="store_true", help="Prefer stdout.log finished lines over viewer JSON")
    parser.add_argument("--coarse", action="store_true", help="Ignore score.json and summarize viewer/stdout rows")
    args = parser.parse_args()

    run_dir = Path(args.run_dir).expanduser().resolve()
    if not args.coarse and not args.stdout and print_score_file_summary(run_dir):
        return 0

    rows = rows_from_stdout(run_dir) if args.stdout else rows_from_viewer(run_dir)
    if not rows and not args.stdout:
        rows = rows_from_stdout(run_dir)
    print_summary(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
