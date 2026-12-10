# Real-image evaluation

## Local release checks

From `truetrace-api`, use the Python 3.11 virtual environment. Build the frontend with `npm run build` first, then run `python -m tools.release_smoke`. It starts temporary loopback servers and checks successful uploads, cache replay, invalid files, the size limit, a detector failure, backend outage, and the privacy page. Cache and storage are simulated. No deployment credentials are needed.

Add `--near-limit` to submit a valid PNG close to 10 MiB through both local services and check that the returned diagnostic maps stay within 1024 pixels. Repeat the upload in staging to verify the hosting provider accepts it.

Run `python -m tools.measure_load --size 1536 --concurrency 1 2 4` to measure concurrent uncached uploads in the API process. This reports process peak memory and latency without a hosted proxy or external storage.

The synthetic benchmark (`python -m tools.benchmark_1000`) exercises code paths. Measure real-world accuracy with labeled images you have permission to evaluate. Keep image files outside Git.

Create a CSV manifest with `path,label,source,split` and an optional `group` column. Paths are relative to the manifest. Labels are `authentic`, `manipulated_image`, `document_tampered`, or `ai_generated`; splits are `tune` or `eval`. Use `source` for a meaningful origin such as `camera`, `social_media`, `scanner`, or a specific image generator. Assign related versions of one original image the same group and split. The evaluator rejects exact duplicates and declared groups across splits.

Run from `truetrace-api`:

```text
python -m tools.evaluate path/to/manifest.csv
python -m tools.evaluate path/to/manifest.csv --split tune --ablate
```

The default command reads the untouched `eval` split and prints per-source precision, recall, false-positive rate on authentic images, and counts for each verdict. The current detector abstains on originals, so use the false-positive rate and verdict counts to interpret those cases. Use `--split tune --ablate` to see what changes when each detector's signal is set to zero while all thresholds and safeguards remain in place. This measures the contribution of each signal under the current rules. Tune on the tuning split and evaluate the resulting rules on untouched images.

## Data still needed

Add an optional `purpose` column to reproduce the upload settings. Set it to `receipt` on genuine and altered receipt cases when measuring receipt investigations. Choose purpose from the investigation context and keep it independent of the ground-truth label.

To compare the existing detector with the local AI origin model at its published 0.65 threshold, add `--ai-origin-model models/ai-origin/slop-detect-vit-s.onnx`. The baseline is independent of the server's model setting.

No real image set is currently in this project. A public AI-image benchmark alone cannot validate edited product photos or altered receipts. The [NIST OpenMFC set](https://mfc.nist.gov/) requires registration and a data license. The [DeepfakeJudge dataset](https://huggingface.co/datasets/MBZUAI/DeepfakeJudge-Dataset) is access restricted. The [TGIF dataset](https://github.com/IDLabMedia/tgif-dataset) covers image inpainting and has a stated CC BY-SA 4.0 license, but does not cover receipt alterations. Record source licenses and consent before adding data locally; do not commit raw images to this repository.
