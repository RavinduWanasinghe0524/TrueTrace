# TrueTrace Caller Check

## Product idea

Start with a question people need to answer after an unexpected call: **Can I trust what the caller is asking me to do?**

The user enters a number and can optionally select the caller’s claim and request. TrueTrace returns a short report with the number’s available information, any matching public business listing, relevant scam patterns, and a safe next step. Each finding shows its source, when it was checked, and what it covers. A public listing can identify the number a business publishes. The identity of the caller in a specific call can still be unknown.

**Signature feature: Check the claim.** If someone says they are from a bank and asks for a one-time code, the report explains why the request is risky and helps the user find a published callback number for the claimed bank. The warning still works when TrueTrace has never seen the incoming number. For the first version, use structured choices for the claim and request so users can get advice without pasting a private message.

## Phase 1 — Scope and data sources

- [x] Choose Sri Lanka (+94) for the first pilot. Validate demand in the pilot.
- [x] Define the five report outcomes and how findings can appear together.
- [x] Review public sources and define coverage, limitations, attribution, cost, and refresh rules. Confirm reuse before storing directory records.
- [x] Draft the privacy notice, retention rules, rate limits, and correction process.
- [x] Exclude private personal profiles from the first version and define later opt-in controls.

See the [Phase 1 pilot specification](CALLER_SAFETY_PHASE_01.md) for the decisions and Phase 2 acceptance fixtures.

## Phase 2 — Build the lookup and evidence report

- [ ] Add a country selector and accept international or local number formats. Normalize numbers and reject invalid input before calling any provider.
- [ ] Show country and line type only when supported by the source. Handle missing results and provider outages with clear messages.
- [ ] Match business numbers using approved public listings. Show source links and dates, and display conflicting records side by side with an explanation.
- [ ] Build the report around **Number information**, **Public listing**, **Caller’s request**, and **What to do next**. Give every claim a source or say that it remains unknown.
- [ ] Prevent bulk enumeration and verify that logs and error messages omit full numbers. Check that rate limits and temporary caching work as expected.

## Phase 3 — Build “Check the claim”

- [ ] Add structured selections for common caller claims such as bank staff, delivery service, or government office.
- [ ] Add common requests such as one-time codes, payments, remote access, and links. Use a reviewed set of rules to explain why a request deserves caution.
- [ ] Show independent callback information when an official source is available. Otherwise, direct the user to the organization’s own site, app, or a number they already trust.
- [ ] Treat mismatched directory entries as an incomplete finding. Account for reassigned numbers, spoofed caller IDs, and stale listings in the report copy.
- [ ] Test the full flow using a legitimate business call, a spoofed business number, an unknown number with a risky request, and conflicting listings.

## Phase 4 — Pilot and release

- [ ] Verify public business matches and measure wrong or stale matches on a labeled pilot set. Report the share of lookups that come back unknown.
- [ ] Observe users doing two tasks: explaining what a business match means and finding a safe way to verify a suspicious request.
- [ ] Test keyboard and mobile layouts, provider outages, rate limits, and attempts to perform bulk lookups.
- [ ] Add a way to report incorrect listings. Require corroboration and moderation before displaying community scam reports publicly. Keep report dates visible and expire stale signals.
- [ ] Release the opt-in pilot once users can distinguish a public number match from a verified caller and complete the suggested next action.

**First useful release:** a single-country lookup with sourced public business matches, a short caller-request checklist, and an independent verification step. Measure success by whether users can safely decide what to do after an unexpected call.
