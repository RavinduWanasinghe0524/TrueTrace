# TrueTrace roadmap

Goal: a trustworthy image investigation assistant for online-sale photos, damage claims, and receipts. Each report explains the evidence, uncertainty, and next step. Work through the phases in order; release only after the checks in Phase 5 pass.

## Phase 1 — Make current behavior honest and safe

- [x] Launch with JPEG/PNG only; remove PDF/Word from the uploader, FAQ, and guides.
- [x] Align the 10 MB upload limit across browser, Next.js route, API, and copy; cap decoded image dimensions and reject corrupt or mislabeled files.
- [x] Preserve the complete report and debug images in cached responses.
- [x] Retain only anonymous aggregate fields for 30 days, remove legacy identifying fields at API startup, and align privacy copy.
- [x] Return useful errors without backend exception details and time out the Next.js to Python request.
- [ ] Limit by a signed client IP behind the web proxy and reject production uploads during Redis outages. Concurrent request checks are written but must be run in a working async test environment.
- [x] Count stats by verdict category and show unavailable stats as unavailable.

## Phase 2 — Establish reliable detection

In progress: cautious result wording, an inconclusive state, focused diagnosis tests, a real-image evaluation command, and worker-thread execution are implemented. Accuracy, calibration, detector value, and load measurements remain open until real labeled images and a runnable async test environment are available.

- [ ] Collect a consented, labeled real-world set: original camera photos, ordinary edits, AI images from several generators, resaved/social-media images, receipts, and altered receipts.
- [ ] Split that set into tuning and untouched evaluation groups. Record precision, recall, and false-positive rate by category and image source.
- [x] Replace unsupported certainty language with cautious findings, hide uncalibrated percentages, and return inconclusive when checks fail or find no strong signal.
- [ ] Calibrate findings against the untouched real-image evaluation set.
- [ ] Verify which detectors add value on the real set; remove or revise checks that mainly respond to compression, scanning, or resizing.
- [x] Add focused tests for diagnosis thresholds, detector failures, and the inconclusive API response shape.
- [ ] Run the upload and cache tests in a working async environment and add an end-to-end response check.
- [x] Move CPU-heavy detector work off the async event loop.
- [ ] Measure latency and memory with several concurrent uploads.

## Phase 3 — Build the distinctive investigation report

- [ ] Define one report structure: claim being checked, finding, supporting signal, alternative explanation, evidence image/region, and recommended next step.
- [ ] Ask the user what they are checking: product photo, damage claim, receipt, or general image. Keep the image analysis shared; tailor explanation and next steps.
- [ ] Show a small number of evidence cards in plain language. Let users inspect full detector details on demand.
- [ ] Add Content Credentials (C2PA) verification as a separate provenance signal; explain that missing credentials do not prove manipulation.
- [ ] Add a downloadable/shareable report only after deciding retention, access, expiration, and redaction rules.
- [ ] Test reports with target users to see whether they understand uncertainty and know what to do next.

## Phase 4 — Redesign the UI

- [ ] Replace neon gradients, glowing glass, particles, radar visuals, and decorative motion with a restrained editorial look: warm off-white background, dark ink text, one muted accent, strong type hierarchy, generous spacing.
- [ ] Make the first screen a clear upload and purpose choice. State supported files, limits, privacy, and expected wait beside the action.
- [ ] Make the result page read like an investigation: summary, evidence, uncertainty, next steps, then technical details. Avoid a giant percentage as the main verdict.
- [ ] Use real icons and restrained illustrations instead of emoji and generic AI imagery. Keep animations only where they explain progress or a state change.
- [ ] Check mobile layout, keyboard operation, visible focus, contrast, alt text, and reduced-motion behavior.

## Phase 5 — Release checks and cleanup

- [ ] Make `npm run lint` and the production build pass.
- [ ] Make Python tests collect and pass in the documented virtual environment; separate manual database scripts and benchmarks from automated tests.
- [ ] Run end-to-end cases for first upload, repeated upload, unsupported file, oversized file, backend outage, and detector failure.
- [ ] Run a small concurrency and memory test at the expected launch traffic.
- [ ] Update README, user guide, FAQ, privacy page, and deployment settings to match the shipped behavior.
- [ ] Remove the unused TypeScript analyzer and document converter if the live path does not need them, then remove dependencies used only by those files.
