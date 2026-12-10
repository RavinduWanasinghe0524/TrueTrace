# Phase 3 report review

## Privacy and export rules

The report download is created only after a click, in the browser. TrueTrace does not create a server-side share link or store the downloaded report. The text file excludes the uploaded image, file name, raw metadata, diagnostic views, and numeric detector scores. Its recipient controls access and deletion; the app cannot expire a local copy. The ordinary API result remains subject to the existing 24-hour cache policy.

Content Credentials are a separate provenance check. A missing credential is not evidence of manipulation. An untrusted signer is reported separately from a broken credential. A credential that passes the SDK's checks is not proof that the pictured claim is true. The current integration does not configure a separate maintained trust list.

## Completed live walkthrough

The project owner uploaded an image they confirmed was AI generated. The live report said “No Strong Signs Found,” which did not answer their question about origin. The report now puts origin first and can surface an explicit AI creation declaration from Content Credentials. Detector accuracy still needs evaluation against labeled images.

This walkthrough covered one image in the general image workflow. The owner identified the gap in the headline. Their interpretation of the revised report and its recommended next step have yet to be observed.

## Broader user testing

Use at least one realistic product photo, damage photo, receipt, and general image with consent. Show a report to people who might use it for those tasks. Do not explain the report before asking:

1. What conclusion would you draw from this report?
2. What could explain the signal besides manipulation?
3. Can you point to the evidence shown, and does it identify an exact edited region?
4. What would you do next?
5. What does the Content Credentials result tell you?

Record misunderstandings and use them to revise the report language.
