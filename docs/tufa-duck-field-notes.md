# Tufa Duck Field Notes

The useful foundation from Tufa Labs is the Duck harness, not the Kaggle notebook wrapper.

Duck turns ARC-AGI-3 games into a coding-agent loop:

- current frame image;
- compact ASCII grid;
- object segmentation;
- history and before/after transitions;
- valid actions;
- `action(actions)` available inside a Python REPL.

The model is expected to inspect, hypothesize, probe, search, and act through code. Tufa's milestone version uses `vrfai/Qwen3.6-27B-FP8` through local vLLM and keeps Kaggle runtime offline by attaching wheelhouse/model datasets.

Key files after bootstrapping Duck:

- `vendor/duck-harness/ARC3-Inference/inference/agent/prompts.py`
- `vendor/duck-harness/ARC3-Inference/inference/agent/tool_agent.py`
- `vendor/duck-harness/ARC3-Inference/inference/agent/python_tool_sandbox.py`
- `vendor/duck-harness/ARC3-Inference/inference/utils/segmentation.py`
- `vendor/duck-harness/ARC3-Inference/inference/framework/solver.py`
- `vendor/duck-harness/ARC3-Inference/inference/framework/kaggle.py`

Best first improvements:

- Add `last_diff` to runtime state:
  - changed cell count;
  - moved-object candidates by segmentation hash/overlap;
  - appeared/disappeared components;
  - HUD-only likelihood;
  - score/level/action result flags.
- Add memory compaction that preserves evidence and failed probes, not chat turns.
- Add click/action effect priors as evidence available to the REPL.
- Mine viewer artifacts to build a failure-mode table per game and prompt/tool ablation list.

Contrast with direct VLM-policy notebooks:

- Gemma-style agents usually emit JSON actions from recent frame images and reflection memory.
- Duck gives the model a live programming surface, enabling local search and precise object inspection.
- The strongest hybrid direction is to keep Duck's REPL and add cheap action-effect priors from VLM-policy notebooks.
