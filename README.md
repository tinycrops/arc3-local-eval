# ARC-3 Local Eval Kit

Portable workspace for evaluating ARC-AGI-3 agents on another Linux machine and keeping Kaggle submission metadata correct when a local run is worth pushing.

This repo is a thin command layer around Tufa Labs' Duck harness. It does not vendor the full Duck checkout by default; use `scripts/bootstrap_duck.py` to clone it into `vendor/duck-harness` on the target machine.

## Quick Start

```bash
git clone <this-repo> arc3-local-eval
cd arc3-local-eval

python3 scripts/bootstrap_duck.py
python3 scripts/local_eval.py --game ft09-0d8bbf25 --passes 1 --minutes 10
python3 scripts/collect_results.py vendor/duck-harness/example-run
```

For a real local eval, use a GPU box with Python 3.12, `uv`, CUDA, and enough VRAM for the selected local vLLM model. Tufa's milestone path targets `vrfai/Qwen3.6-27B-FP8`; the Kaggle RTX Pro 6000 path uses offline wheelhouse/model datasets.

## Layout

- `scripts/bootstrap_duck.py` clones or updates `Tufalabs/duck-harness`.
- `scripts/local_eval.py` wraps `ARC3-Inference/make interactive` with common overrides.
- `scripts/collect_results.py` summarizes Duck run directories.
- `tools/kaggle/arc3_kernel.py` patches and validates ARC-3 Kaggle kernel metadata.
- `tools/kaggle/arc3-kaggle.md` is the Kaggle CLI/offline submission reference.
- `docs/tufa-duck-field-notes.md` captures the architecture and improvement directions from the investigation.

## Local Eval

Bootstrap:

```bash
python3 scripts/bootstrap_duck.py --path vendor/duck-harness
```

Install Duck deps:

```bash
cd vendor/duck-harness/ARC3-Inference
uv sync --locked
```

Run one quick public-game smoke:

```bash
cd /path/to/arc3-local-eval
python3 scripts/local_eval.py \
  --duck vendor/duck-harness \
  --game ft09-0d8bbf25 \
  --passes 1 \
  --minutes 10 \
  --run-name smoke-ft09
```

Run official-tag eval:

```bash
python3 scripts/local_eval.py \
  --duck vendor/duck-harness \
  --official \
  --passes 3 \
  --minutes 30 \
  --experiment-hours 3 \
  --run-name official-3pass
```

Summarize a run:

```bash
python3 scripts/collect_results.py /path/to/run-dir
```

## Kaggle Prep

Patch a notebook directory for ARC-3 RTX/offline submission:

```bash
python3 tools/kaggle/arc3_kernel.py /path/to/kernel-dir \
  --owner "$KAGGLE_USERNAME" \
  --slug my-arc3-agent \
  --code-file notebook.ipynb \
  --dataset-source owner/offline-wheelhouse \
  --dataset-source owner/model-snapshot
```

Push only when you intend to spend a Kaggle run:

```bash
python3 tools/kaggle/arc3_kernel.py /path/to/kernel-dir \
  --owner "$KAGGLE_USERNAME" \
  --slug my-arc3-agent \
  --code-file notebook.ipynb \
  --push
```

## What To Innovate First

Start by improving the Duck runtime, not the notebook wrapper:

- Add first-class transition diffs: moved object candidates, appeared/disappeared components, HUD-only likelihood.
- Replace eviction-only memory with compact evidence memory.
- Expose click/action effect priors as REPL evidence.
- Mine viewer traces to identify prompt/tool failure modes.

See [docs/tufa-duck-field-notes.md](docs/tufa-duck-field-notes.md).
