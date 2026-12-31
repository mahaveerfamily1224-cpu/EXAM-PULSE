# Official PDF fallback for AI draft intake

Use this path when the official recruiting portal blocks the GitHub Actions runner or the URL fetch times out.

1. Open the official recruiting authority website in your browser and download the official notification PDF.
2. In this repository, open the incoming/ folder and choose Add file → Upload files.
3. Upload the PDF (maximum 12 MB), then commit it to the main branch. Use a clear filename, for example tnpsc-group4-notice.pdf.
4. Open Actions → EXAM PULSE AI draft from official URL → Run workflow.
5. Enter the canonical official URL and the registered source ID (for TNPSC, use tnpsc).
6. In local_pdf_path, enter the exact repository path, for example incoming/tnpsc-group4-notice.pdf.
7. Run the workflow. It reads the committed PDF instead of trying to download it, then creates a review-only AI draft.
8. Inspect the extracted values and field evidence. Do not approve missing or unsupported facts. Publication still requires the separate owner approval step.

Important limitations:
- The PDF must contain selectable text. Scanned-image OCR is not supported by this workflow.
- A PDF upload does not make the source trusted. The source ID must resolve to an enabled official portal and the URL must match its registered domain.
- The workflow creates a draft only; it does not automatically publish a vacancy.
- Issue attachments are not currently consumed by the issue-intake workflow. Upload the PDF to incoming/ and use the workflow-dispatch method above.
- Remove the committed PDF from the repository after processing if you do not want to retain it. Do not upload candidate-specific hall tickets or documents containing personal information.
