# ARC-3 Kaggle CLI Reference

## Competition constants

- Competition slug: `arc-prize-2026-arc-agi-3`
- Preferred RTX accelerator ID: `NvidiaRtxPro6000`
- Required ARC-3 RTX constraint: internet disabled for RTX sessions.

Kaggle pages are often JS-rendered. If a detail is high impact or likely to have changed, verify against the live competition page/discussions before pushing a paid/limited run.

## Metadata fields

Kaggle kernel metadata:

- `id`: `owner/kernel-slug`
- `title`: display title
- `code_file`: source notebook/script path relative to `kernel-metadata.json`
- `language`: usually `python`
- `kernel_type`: `notebook` for `.ipynb`, `script` for `.py`
- `is_private`: keep `true` by default
- `enable_gpu`: `true`
- `enable_internet`: `false`
- `machine_shape`: `NvidiaRtxPro6000`
- `dataset_sources`: `["owner/dataset-slug"]`
- `competition_sources`: `["arc-prize-2026-arc-agi-3"]`
- `kernel_sources`: `["owner/kernel-slug"]`
- `model_sources`: `["owner/model-slug/framework/variation/version"]`

## Commands

```bash
kaggle kernels init -p /path/to/kernel-dir
kaggle kernels pull owner/kernel-slug -p /path/to/kernel-dir -m
kaggle kernels push -p /path/to/kernel-dir --accelerator NvidiaRtxPro6000 --timeout 32400
kaggle competitions submit arc-prize-2026-arc-agi-3 -k owner/kernel-slug -v VERSION -m "message"
kaggle kernels output owner/kernel-slug -p /tmp/arc3-output -o
kaggle kernels files owner/kernel-slug
```

## Offline packaging checklist

- Add all ARC data through `competition_sources`.
- Add model weights through Kaggle datasets or Kaggle model sources.
- Vendor non-default Python wheels as dataset inputs.
- Replace external URLs with `/kaggle/input/...` paths.
- Fail fast if expected input directories/files are missing.
- Print CUDA device and package versions at startup for debugging.
- Keep secrets and API keys out of notebooks; competition notebooks must run offline.
