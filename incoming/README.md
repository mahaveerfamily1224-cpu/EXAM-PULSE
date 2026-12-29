# Official PDF input for AI draft workflow

When an official recruitment portal blocks GitHub Actions with HTTP 403:

1. Download the official notification PDF in your browser.
2. Upload the PDF into this `incoming/` folder using GitHub's Add file > Upload files.
3. Commit the upload to the `main` branch.
4. Open Actions > EXAM PULSE AI draft from official URL > Run workflow.
5. Enter the canonical official notification URL, the registered source ID (for BHEL: `bhel`), and the repository-relative PDF path, for example `incoming/bhel-et-notification.pdf`.
6. Leave the PDF path blank only when you want the workflow to fetch the URL directly.

The PDF must be under 12 MB and contain selectable text. Scanned-image OCR is not supported yet. The workflow only creates a review artifact; it never publishes automatically. Remove the uploaded PDF from the repository after processing if you do not want to keep it there.
