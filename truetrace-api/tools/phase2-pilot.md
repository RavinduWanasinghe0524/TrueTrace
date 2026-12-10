# Phase 2 photo pilot

Two photographs came from [scikit-image v0.25.2](https://github.com/scikit-image/scikit-image/tree/v0.25.2/skimage/data). The portrait of astronaut Eileen Collins is attributed to NASA and the DSCOVR launch photo to SpaceX. The [scikit-image documentation](https://scikit-image.org/docs/0.21.x/api/skimage.data.html) records their public domain status. These published copies have unknown processing history and serve as camera-derived controls.

For each file, one derivative was resized to half its dimensions and saved as JPEG at quality 55. Another had a rectangular copy of the top left third pasted into the same image at its midpoint and was saved at quality 90. The three portrait files shared one group and the three launch files shared the other.

| Cases | Original checks | Revised checks |
|---|---|---|
| 4 camera-derived controls | 3 possible AI, 1 possible alteration | 4 possible alteration |
| 2 copy-move variants | 2 possible alteration | 2 possible alteration |

Low high-frequency energy produced the false AI flag on the resaved portrait. Periodic peaks produced both false AI flags on the launch image and its resized copy. Removing those rules eliminated the AI flags on the pilot. The alteration warning remained on all four controls. Neutralizing ELA, noise, or metadata individually in the original checks also left the pilot false-positive count unchanged. This result does not settle detector value on other images.

Both groups informed the change. The second run is a replay of known cases. A new untouched group is needed before making calibration or accuracy claims. This pilot contains no AI-generated examples, receipts, real social media downloads, or original camera files. The raw photos and derivatives are local and ignored by Git.
