#!/usr/bin/env python3
"""Prepare and optionally submit an ARC-3 Kaggle kernel on RTX Pro 6000."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path


COMPETITION = "arc-prize-2026-arc-agi-3"
ACCELERATOR = "NvidiaRtxPro6000"
NETWORK_PATTERNS = (
    "requests.",
    "urllib.request",
    "http://",
    "https://",
    "wget ",
    "curl ",
    "huggingface_hub",
    "snapshot_download",
    "from_pretrained(",
    "pip install",
    "!pip",
)


def load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def dump_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "arc3-kernel"


def infer_code_file(kernel_dir: Path, explicit: str | None) -> str:
    if explicit:
        return explicit
    candidates = sorted(kernel_dir.glob("*.ipynb")) + sorted(kernel_dir.glob("*.py"))
    if len(candidates) == 1:
        return candidates[0].name
    if not candidates:
        raise SystemExit("No .ipynb or .py code file found; pass --code-file.")
    names = ", ".join(p.name for p in candidates)
    raise SystemExit(f"Multiple code files found ({names}); pass --code-file.")


def infer_owner(metadata: dict, explicit: str | None) -> str:
    if explicit:
        return explicit
    kernel_id = str(metadata.get("id", ""))
    if "/" in kernel_id:
        return kernel_id.split("/", 1)[0]
    env_owner = os.environ.get("KAGGLE_USERNAME")
    if env_owner:
        return env_owner
    kaggle_json = Path.home() / ".kaggle" / "kaggle.json"
    if kaggle_json.exists():
        try:
            username = json.loads(kaggle_json.read_text(encoding="utf-8")).get("username")
            if username:
                return str(username)
        except json.JSONDecodeError:
            pass
    raise SystemExit("Cannot infer Kaggle owner; pass --owner or set KAGGLE_USERNAME.")


def patch_metadata(args: argparse.Namespace) -> tuple[dict, str]:
    kernel_dir = Path(args.kernel_dir).expanduser().resolve()
    kernel_dir.mkdir(parents=True, exist_ok=True)
    metadata_path = kernel_dir / "kernel-metadata.json"
    metadata = load_json(metadata_path)

    code_file = infer_code_file(kernel_dir, args.code_file or metadata.get("code_file"))
    code_path = kernel_dir / code_file
    if not code_path.exists():
        raise SystemExit(f"Code file does not exist: {code_path}")

    owner = infer_owner(metadata, args.owner)
    title = args.title or metadata.get("title") or Path(code_file).stem.replace("-", " ").replace("_", " ").title()
    slug = args.slug or (metadata.get("id", "").split("/", 1)[1] if "/" in str(metadata.get("id", "")) else slugify(title))
    kernel_type = "notebook" if code_file.endswith(".ipynb") else "script"

    metadata.update(
        {
            "id": f"{owner}/{slug}",
            "title": title,
            "code_file": code_file,
            "language": "python",
            "kernel_type": kernel_type,
            "is_private": True,
            "enable_gpu": True,
            "enable_internet": False,
            "machine_shape": ACCELERATOR,
        }
    )
    metadata.setdefault("dataset_sources", [])
    metadata.setdefault("kernel_sources", [])
    metadata.setdefault("model_sources", [])
    metadata["competition_sources"] = sorted(set(metadata.get("competition_sources", []) + [COMPETITION]))

    for field, values in (
        ("dataset_sources", args.dataset_source),
        ("kernel_sources", args.kernel_source),
        ("model_sources", args.model_source),
    ):
        if values:
            metadata[field] = sorted(set(metadata.get(field, []) + values))

    dump_json(metadata_path, metadata)
    return metadata, code_path.read_text(encoding="utf-8", errors="ignore")


def warn_network_patterns(source_text: str) -> list[str]:
    found = []
    lower_source = source_text.lower()
    for pattern in NETWORK_PATTERNS:
        if pattern.lower() in lower_source:
            found.append(pattern)
    return found


def run(cmd: list[str]) -> None:
    print("+ " + " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kernel_dir", help="Directory containing the notebook/script and kernel-metadata.json")
    parser.add_argument("--owner", help="Kaggle username/owner slug")
    parser.add_argument("--slug", help="Kernel slug")
    parser.add_argument("--title", help="Kernel title")
    parser.add_argument("--code-file", help="Notebook or script filename relative to kernel_dir")
    parser.add_argument("--dataset-source", action="append", default=[], help="Add owner/dataset-slug input")
    parser.add_argument("--kernel-source", action="append", default=[], help="Add owner/kernel-slug input")
    parser.add_argument("--model-source", action="append", default=[], help="Add Kaggle model source input")
    parser.add_argument("--timeout", type=int, default=32400, help="Kernel timeout seconds for push command")
    parser.add_argument("--push", action="store_true", help="Run kaggle kernels push after patching metadata")
    parser.add_argument("--submit", action="store_true", help="Run kaggle competitions submit after patching metadata")
    parser.add_argument("--version", help="Kernel version number to submit")
    parser.add_argument("--message", default="ARC-3 RTX offline submission", help="Submission message")
    args = parser.parse_args()

    metadata, source_text = patch_metadata(args)
    kernel_id = metadata["id"]
    kernel_dir = str(Path(args.kernel_dir).expanduser().resolve())

    print(f"Prepared {kernel_id}")
    print(f"Metadata: {Path(kernel_dir) / 'kernel-metadata.json'}")

    network_hits = warn_network_patterns(source_text)
    if network_hits:
        print("WARNING: possible runtime internet dependencies found: " + ", ".join(network_hits), file=sys.stderr)

    push_cmd = ["kaggle", "kernels", "push", "-p", kernel_dir, "--accelerator", ACCELERATOR]
    if args.timeout:
        push_cmd.extend(["--timeout", str(args.timeout)])
    submit_cmd = ["kaggle", "competitions", "submit", COMPETITION, "-k", kernel_id, "-m", args.message]
    if args.version:
        submit_cmd.extend(["-v", str(args.version)])

    if args.push:
        run(push_cmd)
    else:
        print("Push command:")
        print("  " + " ".join(push_cmd))

    if args.submit:
        if not args.version:
            print("WARNING: submitting without --version may submit Kaggle's default/latest version.", file=sys.stderr)
        run(submit_cmd)
    else:
        print("Submit command:")
        print("  " + " ".join(submit_cmd))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
