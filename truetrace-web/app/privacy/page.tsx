import type { Metadata } from 'next';
import Link from 'next/link';

export const metadata: Metadata = { title: 'Privacy | TrueTrace' };

export default function PrivacyPage() {
  return (
    <main className="shell privacy-content">
      <Link href="/" className="support-link">Back to TrueTrace</Link>
      <h1>Privacy</h1>
      <h2>Image processing and reports</h2>
      <p>TrueTrace processes the uploaded image to generate a report. The server can cache the report for up to 24 hours, including detector findings and diagnostic views derived from the image. The original uploaded file is discarded after processing.</p>
      <h2>Rate limits and statistics</h2>
      <p>TrueTrace uses your network address to limit uploads to 10 per hour when rate limiting is enabled. The rate limit entry expires after an hour. Anonymous analysis records used for statistics expire after 30 days.</p>
      <h2>Local downloads</h2>
      <p>The redacted text report is generated on your device. The downloaded copy is under your control.</p>
      <a className="support-link" href="mailto:support@ironlogix.com">Contact support about privacy</a>
    </main>
  );
}
