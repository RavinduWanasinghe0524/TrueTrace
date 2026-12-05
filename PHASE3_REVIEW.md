# Phase 3 report review

## Privacy and export rules

The report download is created only after a click, in the browser. TrueTrace does not create a server-side share link or store the downloaded report. The text file excludes the uploaded image, file name, raw metadata, diagnostic views, and numeric detector scores. Its recipient controls access and deletion; the app cannot expire a local copy. The ordinary API result remains subject to the existing 24-hour cache policy.

Content Credentials are a separate provenance check. A missing credential is not evidence of manipulation. An untrusted signer is reported separately from a broken credential. A credential that passes the SDK's checks is not proof that the pictured claim is true. The current integration does not configure a separate maintained trust list.

## Target user check still needed

Use at least one realistic product photo, damage photo, receipt, and general image with consent. Show a report to people who might use it for those tasks. Do not explain the report before asking:

1. What conclusion would you draw from this report?
2. What could explain the signal besides manipulation?
3. Can you point to the evidence shown, and does it identify an exact edited region?
4. What would you do next?
5. What does the Content Credentials result tell you?

Record misunderstandings and revise the report language before checking the final Phase 3 task. Do not infer comprehension from the automated tests.
