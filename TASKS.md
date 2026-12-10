# TrueTrace roadmap

Goal: a trustworthy image investigation assistant for online-sale photos, damage claims, and receipts. Each report explains the evidence, uncertainty, and next step. Work through the phases in order; release only after the checks in Phase 5 pass.

Future feature plan: [TrueTrace Caller Check](CALLER_SAFETY_TASKS.md).

## Phase 1 — Make current behavior honest and safe

- [x] Launch with JPEG/PNG only; remove PDF/Word from the uploader, FAQ, and guides.
- [x] Align the 10 MB upload limit across browser, Next.js route, API, and copy; cap decoded image dimensions and reject corrupt or mislabeled files.
- [x] Preserve the complete report and debug images in cached responses.
- [x] Retain only anonymous aggregate fields for 30 days, remove legacy identifying fields at API startup, and align privacy copy.
- [x] Return useful errors without backend exception details and time out the Next.js to Python request.
- [x] Limit by a signed client IP behind the web proxy and reject production uploads during Redis outages. Concurrent request checks pass.
- [x] Count stats by verdict category and show unavailable stats as unavailable.

## Phase 2 — Establish reliable detection

In progress: the [two-photo pilot](truetrace-api/tools/phase2-pilot.md) exposed false AI and alteration flags. Two frequency checks were removed and the evaluation tool now supports detector comparisons and related-image split checks. Representative accuracy and calibration still need a broader labeled set.

- [ ] Collect a consented, labeled real-world set: original camera photos, ordinary edits, AI images from several generators, resaved/social-media images, receipts, and altered receipts.
- [ ] Split that set into tuning and untouched evaluation groups. Record precision, recall, and false-positive rate by category and image source.
- [x] Replace unsupported certainty language with cautious findings, hide uncalibrated percentages, and return inconclusive when checks fail or find no strong signal.
- [ ] Calibrate findings against the untouched real-image evaluation set.
- [ ] Verify which detectors add value on the real set; remove or revise checks that mainly respond to compression, scanning, or resizing.
- [x] Add focused tests for diagnosis thresholds, detector failures, and the inconclusive API response shape.
- [x] Add an opt-in local AI origin model and compare it against the prior detector on the [small photo and illustration pilot](truetrace-api/tools/phase2-pilot.md).
- [x] Run upload and cache tests in a working async environment and add an ASGI response check.
- [x] Move CPU-heavy detector work off the async event loop.
- [x] Measure local latency and memory with 1, 2, and 4 concurrent uploads; keep production measurement for Phase 5.

## Phase 3 — Build the distinctive investigation report

- [x] Define one report structure: claim being checked, finding, supporting signal, alternative explanation, evidence image/region, and recommended next step.
- [x] Ask the user what they are checking: product photo, damage claim, receipt, or general image. Keep the image analysis shared; tailor explanation and next steps.
- [x] Show a small number of evidence cards in plain language. Let users inspect full detector details on demand.
- [x] Add Content Credentials (C2PA) verification as a separate provenance signal; explain that missing credentials do not prove manipulation.
- [x] Add a downloadable report. It is generated in the browser after an explicit click, with no server-side report storage or share link. It omits the uploaded image, file name, raw metadata, and diagnostic views. Local file access and deletion are controlled by the person who downloads it; there is no server expiration because the server never holds the export.
- [x] Review a live report with the project owner and address their feedback on image origin. The [Phase 3 review](PHASE3_REVIEW.md) records the result and the questions for broader user testing.

## Phase 4 — Redesign the UI

- [x] Replace neon gradients, glowing glass, particles, radar visuals, and decorative motion in the live UI with a restrained editorial look.
- [x] Open with an upload and purpose choice. Show supported files, limits, privacy, and expected wait beside the action.
- [x] Present the investigation as a summary, evidence, uncertainty, next steps, and technical details.
- [x] Use simple icons for navigation and upload, and show the user’s photo and diagnostic images where they provide context. Use plain status text during analysis.
- [x] Check desktop and 375 px mobile layouts, keyboard selection and disclosure, focus after analysis and reset, text contrast, image alt text, and the reduced-motion rule.

## Phase 5 — Release checks and cleanup

- [x] Make `npm run lint` and the production build pass.
- [x] Discover and run the Python tests in the documented virtual environment. Keep manual database scripts and benchmarks under `tools/`.
- [x] Run local end-to-end checks for first upload, cached replay, unsupported file, oversized file, backend outage, and detector failure.
- [x] Verify a valid 9.70 MiB PNG passes through both local services and returns bounded diagnostic images. Test hosted ingress separately.
- [x] Measure local concurrency and memory for 1, 2, and 4 parallel uploads. See the [local load results](truetrace-api/tools/load-results.md).
- [x] Update the READMEs, user guide, FAQ, privacy page, and checked-in deployment settings.
- [x] Remove the unused TypeScript analyzer, document converter, retired UI components, and their dependencies.
- [x] Upgrade to Next.js 16.5.1 and React 19.3.1. Lint, the production build, and the local upload smoke suite passed after the upgrade.
- [ ] Rotate the previously tracked MongoDB credential and update the deployed secret.
- [ ] Verify staging behavior with hosted Redis and MongoDB, files near the supported limits, and the expected launch traffic. Finish Phase 2 calibration before release.
