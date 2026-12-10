# Caller Check pilot specification

## Pilot scope

Use Sri Lanka (+94) as the first market. This is a practical starting point because the numbering authority, bank directory, and fraud guidance are available from local institutions. User demand is still a hypothesis. Recruit adults who receive unexpected bank or government calls during the pilot.

Accept individual Sri Lankan mobile and fixed-line numbers in local or international format. Handle public short codes as links to official help, outside reverse lookup. Start with a curated set of licensed banks and public help desks. Keep personal names, subscriber records, contact imports, user-submitted accusations, and bulk lookup outside the first release.

## Report decisions

| Finding | When to show it | What the user sees |
| --- | --- | --- |
| Invalid or unsupported number | Input fails parsing or falls outside pilot scope | Explain what to correct. Keep the caller-request check accessible. |
| Number information only | Number matches the numbering plan but has no usable directory match | Show country and line type if known. Show “No verified public listing found” or “Listing check unavailable,” as appropriate. |
| Public business match | A fresh, approved listing contains the exact normalized number | Show the organization, the published purpose of that number, the source link, and the check date. Say the listing cannot establish who placed the call. |
| Conflicting or stale records | Approved sources genuinely disagree about the same number or its purpose, or the record is past its review window | Explain the conflict or age. Omit one-click callback from the affected record and link to the organization’s official contact page. |
| Risky caller request | The user selects a request such as sharing an OTP or PIN, transferring money under pressure, or installing remote access software | Explain the concern and offer an independent verification step even if the number is invalid, unknown, or listed to a real business. |

Show number, listing, and request results independently. A business match leaves request warnings in place. Use exact normalized matches only. A main office and a customer hotline can have different numbers, so retain both purposes. Where the user selects a claimed organization, choose the verification destination from its reviewed official contact page. Never build that destination from the incoming number or text supplied by the caller.

## Source register

Reviewed December 11, 2026. These are sources for a small, manually reviewed pilot. Public visibility does not provide permission for scraping or bulk republication. Verify reuse terms before storing directory records or use source links as the fallback.

| Source and role | Coverage and limitations | Cost, attribution, and review |
| --- | --- | --- |
| [TRCSL numbering policy](https://www.trc.gov.lk/pages_e.php?id=23) and [libphonenumber](https://github.com/google/libphonenumber) for format and line type | Public numbering rules and metadata. A valid range leaves assignment, reachability, current operator, and ownership unknown. Return “unknown” for ambiguous types. See the [library FAQ](https://github.com/google/libphonenumber/blob/master/FAQ.md). | Local parsing has no per-lookup provider charge. Select an implementation with clear licensing and retain its notices. Record the metadata version and review updates monthly. |
| [CBSL authorized financial institutions](https://www.cbsl.gov.lk/en/authorized-financial-institutions) and first-party contact pages for bank lookup and callback | CBSL establishes the institution’s listing. The bank’s own page establishes the purpose of its published number. For example, [Commercial Bank’s contact page](https://www.combank.lk/contact) lists a contact centre separately from the head office. Review both sources before admitting a bank to the directory. | Public pages had no access charge during review. Use editorial checks, link each source, store only approved facts, and recheck every 30 days or after a correction. The refresh period is a pilot rule. |
| [Government Information Centre](https://www.gov.lk/sri-lanka/contactus) for government verification | The government portal publishes a general help channel. An unknown department number can route users to official help without identifying the incoming caller. | Public page had no access charge during review. Link directly and recheck every 30 days. |
| [CBSL scam guidance](https://www.cbsl.gov.lk/en/news/beware-of-online-scams-protect-your-bank-passwords-and-pin) and [Sri Lanka CERT incident reporting](https://www.cert.gov.lk/report_incident) for next steps | Use reviewed warning text and link to current official reporting instructions. The sources do not provide phone-level scam scores. | Public pages had no access charge during review. Link the source for each rule and review guidance monthly and after official alerts. |

## Draft privacy notice

Caller Check uses the phone number you enter and the options you select to generate a report. The pilot asks what the caller claimed and requested using structured choices. It does not ask for your contacts, call audio, messages, or verification codes. The report covers numbering information, approved public organization listings, and guidance about the selected request. To flag a wrong listing, use the correction link and include the official source where possible.

## Retention and abuse controls

| Data | Pilot decision |
| --- | --- |
| Lookup input and report | Process in memory for the current request. No lookup history, report cache, or analytics event containing the number. Send lookup requests as POST bodies and keep them out of URLs, logs, and error reports. |
| Published directory records | Store only approved organization name, public contact number and purpose, source URL, and last checked date. Remove or suppress expired and disputed records pending review. |
| Rate limiting | Start with 10 lookups per client per hour. Store an IP-derived HMAC counter for up to an hour. Strip request bodies from logs at both the application and hosting layers. Disable batch lookup. |
| Corrections and removals | Use the existing support contact. Ask for the organization and official source rather than personal details. Suppress a credible disputed listing while reviewing it, and delete the correction record within 30 days of resolution. |
| Later opt-in profiles | Require an explicit listing choice, verify control of the number, allow removal, and reverify periodically and after a reported reassignment. Phone control alone provides no identity verification. |

Before public testing, verify hosting logs honor these retention choices and confirm that every directory record is permitted for its intended use. Use no external lookup provider in the pilot. The numbering checks run locally and the approved directory is curated manually.

## Phase 2 acceptance fixtures

- Equivalent local and +94 versions of an approved public number produce the same listing result.
- Invalid numbers and numbers outside the pilot still allow users to check the caller’s request.
- A known public number plus a request for an OTP shows both the listing and the warning.
- An unknown number plus the same request shows the same warning.
- An unavailable or stale source cannot produce a current business match or a quick callback.
- Differently purposed numbers for the same organization do not count as conflicting records.
