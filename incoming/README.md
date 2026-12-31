# Official PDF fallback for AI draft intake

Use this path when the official recruiting portal blocks the GitHub Actions runner or the URL fetch times out.

## Preferred fallback: attach the PDF to the intake issue

1. Open the official recruiting authority website in your browser and download the public notification PDF.
2. Attach the PDF to the EXAM PULSE `[AI Intake]` GitHub issue description before creating the issue.
3. If the issue already exists, edit its description, attach the PDF and save. The issue-edited event retries extraction.
4. Keep the PDF under 12 MB and ensure it contains selectable text. Scanned-image OCR is not supported.
5. The workflow downloads the attachment to temporary runner storage, extracts the document and deletes the temporary file. The attachment is not committed to the repository.
6. Review the evidence-backed draft. No vacancy is published automatically; separate owner approval is required.

## Alternative: repository upload and workflow dispatch

1. Upload the official PDF to the `incoming/` folder (maximum 12 MB) and commit it to the `main` branch.
2. Open Actions → EXAM PULSE AI draft from official URL → Run workflow.
3. Enter the canonical official URL, registered source ID (for example, `tnpsc`), and exact repository path in `local_pdf_path`.
4. Run the workflow and inspect the extracted values and field evidence.

Important:
- A PDF upload does not make a source trusted. The source ID must resolve to an enabled official portal and the URL must match its registered domain.
- Do not upload candidate-specific hall tickets or documents containing personal information.
- Remove a committed PDF from the repository after processing if you do not want to retain it.
