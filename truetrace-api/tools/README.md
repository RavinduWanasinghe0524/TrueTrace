# Real-image evaluation

The synthetic `tests/test_benchmark_1000.py` exercises code paths; it does not establish real-world accuracy. Use images you have permission to evaluate and keep them outside Git.

Create a CSV manifest with `path,label,source,split`. Paths are relative to the manifest. Labels are `authentic`, `manipulated_image`, `document_tampered`, or `ai_generated`; splits are `tune` or `eval`. Use `source` for a meaningful origin such as `camera`, `social_media`, `scanner`, or a specific image generator. Keep related versions of one original image in the same split. The evaluator rejects exact duplicates across splits.

Run from `truetrace-api`:

```text
python -m tools.evaluate path/to/manifest.csv
```

The command reads the untouched `eval` split and prints per-source precision, recall, false-positive rate on authentic images, and inconclusive counts. It does not save images or results. Do not tune thresholds using the `eval` split; create a new untouched split if you do.

## Data still needed

No real image set is currently in this project. A public AI-image benchmark alone cannot validate edited product photos or altered receipts. The [NIST OpenMFC set](https://mfc.nist.gov/) requires registration and a data license. The [DeepfakeJudge dataset](https://huggingface.co/datasets/MBZUAI/DeepfakeJudge-Dataset) is access restricted. The [TGIF dataset](https://github.com/IDLabMedia/tgif-dataset) covers image inpainting and has a stated CC BY-SA 4.0 license, but does not cover receipt alterations. Record source licenses and consent before adding data locally; do not commit raw images to this repository.
