# Phase 2 photo pilot

Two photographs came from [scikit-image v0.25.2](https://github.com/scikit-image/scikit-image/tree/v0.25.2/skimage/data). The portrait of astronaut Eileen Collins is attributed to NASA and the DSCOVR launch photo to SpaceX. The [scikit-image documentation](https://scikit-image.org/docs/0.21.x/api/skimage.data.html) records their public domain status. These published copies have unknown processing history and serve as camera-derived controls.

For each file, one derivative was resized to half its dimensions and saved as JPEG at quality 55. Another had a rectangular copy of the top left third pasted into the same image at its midpoint and was saved at quality 90. The three portrait files shared one group and the three launch files shared the other.

| Cases | Original checks | Revised checks |
|---|---|---|
| 4 camera-derived controls | 3 possible AI, 1 possible alteration | 4 possible alteration |
| 2 copy-move variants | 2 possible alteration | 2 possible alteration |

Low high-frequency energy produced the false AI flag on the resaved portrait. Periodic peaks produced both false AI flags on the launch image and its resized copy. Removing those rules eliminated the AI flags on the pilot. The alteration warning remained on all four controls. Neutralizing ELA, noise, or metadata individually in the original checks also left the pilot false-positive count unchanged. This result does not settle detector value on other images.

Both groups informed the change. The second run is a replay of known cases. A new untouched group is needed before making calibration or accuracy claims. This pilot contains no AI-generated examples, receipts, real social media downloads, or original camera files. The raw photos and derivatives are local and ignored by Git.

## Generated image follow-up

On December 11, 2026, the unchanged image classifier was evaluated on rows 0–5 of the `default/train` viewer split of [Real vs AI Corpus](https://huggingface.co/datasets/Zitacron/real-vs-ai-corpus). All six are labeled `ai` and attributed to [AbstractPhil/synthetic-characters](https://huggingface.co/datasets/AbstractPhil/synthetic-characters), which the corpus lists under CC BY 4.0. The images were processed as served by the viewer and were held out from tuning. Downloads from the other candidate sources did not complete during this run.

| Expected label | Possible AI Signals | Possible Image Alteration | No Strong Signs Found |
| --- | --- | --- | --- |
| AI generated (6 images) | 0 | 5 | 1 |

AI recall in this slice was 0 of 6. Neutralizing any single detector still produced zero AI signals. Neutralizing ELA reduced alteration warnings from five to four. The slice has no camera-image controls and cannot estimate an AI false positive rate. The evaluation covers one source of illustrated characters and excludes Content Credentials. It cannot establish accuracy on photographs, receipts, or other generators.

## Local ONNX comparison

The [Slop Detect ViT-S model card](https://huggingface.co/Loke-60000/slop-detect-vit-s-onnx) documents the pinned INT8 model and its 0.65 threshold. On the six generated illustrations above and the six files from the photo pilot, adding this signal changed AI flags from **0/6 to 6/6** on generated images. AI flags stayed at **0/6** on the comparison files (two published photos, two resaves, two copy-move edits). The six comparison files still received alteration warnings. The dataset is too small to estimate deployment accuracy, and overlap with the model's training data is unknown.
