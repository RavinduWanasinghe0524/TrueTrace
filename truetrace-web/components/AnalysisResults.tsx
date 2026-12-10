'use client';

import Image from 'next/image';
import type { AnalysisResult, InvestigationPurpose } from '@/lib/types';

const purposes: Record<InvestigationPurpose, { claim: string; next: string }> = {
  product: { claim: 'Does this product photo reliably show the item being offered?', next: 'Ask the seller for a new photo with an agreed detail. Compare it with the listing and keep the original files.' },
  damage: { claim: 'Does this photo reliably document the claimed damage?', next: 'Request the original camera file and additional angles. Compare them with the claim timeline and inspection records.' },
  receipt: { claim: 'Does this receipt image reliably document the transaction?', next: 'Verify the transaction with the merchant or payment provider through an independent channel. Compare the original receipt with the order record.' },
  general: { claim: 'Does this image show signs that warrant further investigation?', next: 'Request the original file and corroborate the image with an independent source before relying on it.' },
};

const signals: Record<string, { finding: string; alternative: string }> = {
  Metadata: { finding: 'File metadata contains a detail worth checking.', alternative: 'Sharing, export, or privacy tools can remove or change metadata.' },
  ELA: { finding: 'Compression differences appear across the image.', alternative: 'Repeated saving, texture, and ordinary processing can produce similar differences.' },
  'Noise Variance': { finding: 'Image noise varies across the frame.', alternative: 'Lighting, texture, denoising, and camera processing also change noise.' },
  'AI Forensics': { finding: 'Image statistics show an unusual pattern.', alternative: 'Compression, resizing, and other processing can create similar patterns.' },
  'AI Origin Model': { finding: 'The local model found patterns associated with generated images.', alternative: 'Real images can trigger this model, especially after heavy processing.' },
};

export default function AnalysisResults({ result, purpose }: { result: AnalysisResult; purpose: InvestigationPurpose }) {
  const context = purposes[purpose];
  const flagged = result.results.filter((item) => item.result !== 'Pass' && item.score > 0 && !item.details.toLowerCase().includes('unavailable')).slice(0, 3);
  const evidence = flagged.length ? flagged : result.results.filter((item) => item.result === 'Pass').slice(0, 1);
  const provenance = result.provenance ?? { status: 'unavailable', message: 'Content Credentials were not checked for this report.' };
  const aiDeclared = result.provenance?.declaresAiGeneration;
  const origin = aiDeclared
    ? provenance.status === 'untrusted'
      ? 'AI generation declared by an untrusted signer'
      : 'AI generation declared in Content Credentials'
    : result.category === 'ai_generated' ? 'Possible AI signals' : 'Image origin undetermined';

  function downloadReport() {
    const lines = [
      'TrueTrace investigation report',
      `Claim: ${context.claim}`,
      `Image origin: ${origin}`,
      `Image checks: ${result.verdict || 'Inconclusive'}. ${result.summary || ''}`,
      ...evidence.map((item) => `${item.detector}: ${item.result === 'Pass' ? 'No strong irregularity from this check.' : signals[item.detector]?.finding || 'A check returned a finding.'} Alternative: ${signals[item.detector]?.alternative || 'This signal may have another cause.'} Evidence region: whole image; this check does not locate a specific edit.`),
      `Content Credentials: ${provenance.message}`,
      ...(result.aiOriginModelUnavailable ? ['The optional AI origin model could not complete its check.'] : []),
      `Next step: ${context.next}`,
      'These checks are uncalibrated and cannot prove an image is authentic or manipulated.',
    ];
    const url = URL.createObjectURL(new Blob([lines.join('\n\n')], { type: 'text/plain;charset=utf-8' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'truetrace-report.txt';
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  return (
    <section className="report" aria-labelledby="report-heading">
      <header className="report-summary">
        <p className="eyebrow">Investigation report</p>
        <h1 id="report-heading" tabIndex={-1}>{origin}</h1>
        <p><strong>Claim being checked:</strong> {context.claim}</p>
        <p><strong>Image checks: {result.verdict || 'Inconclusive'}.</strong> {result.summary || 'The image checks did not establish a reliable conclusion.'}</p>
        {result.aiOriginModelUnavailable && <p className="report-note">The optional AI origin model could not complete its check.</p>}
      </header>

      <div>
        <h2>Evidence to review</h2>
        <div className="evidence-grid">
          {!evidence.length && <p className="report-card">The checks did not produce a usable supporting signal. Try an original image.</p>}
          {evidence.map((item) => {
            const visual = item.detector === 'ELA' ? result.debugImages?.ela : item.detector === 'Noise Variance' ? result.debugImages?.noiseMap : undefined;
            return (
              <article key={item.detector} className="report-card">
                <p className="eyebrow">{item.detector}</p>
                <h3>{item.result === 'Pass' ? 'No strong irregularity from this check' : signals[item.detector]?.finding || 'A signal needs review'}</h3>
                <p><strong>Alternative explanation:</strong> {signals[item.detector]?.alternative || 'The check is not conclusive on its own.'}</p>
                <p className="report-note">The check covers the whole image and cannot pinpoint an edit.</p>
                {visual && (
                  <figure className="evidence-figure">
                    <Image unoptimized src={visual} alt={`${item.detector} diagnostic view of the uploaded image`} width={368} height={240} />
                    <figcaption className="report-note">Bright or uneven areas can occur during ordinary image processing.</figcaption>
                  </figure>
                )}
              </article>
            );
          })}
        </div>
      </div>

      <section className="report-section" aria-labelledby="provenance-heading">
        <h2 id="provenance-heading">Content Credentials</h2>
        <p>{provenance.message}</p>
        <p className="report-note">Credentials can provide a record of the file’s history. Verify the pictured claim independently.</p>
      </section>

      <section className="report-section report-next" aria-labelledby="next-heading">
        <h2 id="next-heading">Recommended next step</h2>
        <p>{context.next}</p>
      </section>

      <details className="report-disclosure">
        <summary>Full detector details</summary>
        <div>
          {result.results.map((item) => <div key={item.detector} className="detector-detail"><strong>{item.detector} · {item.result}</strong><p className="report-note">{item.details}</p></div>)}
        </div>
      </details>

      <div className="report-export">
        <button type="button" onClick={downloadReport} className="button button-secondary">Download redacted text report</button>
        <p className="report-note">Created on your device. The download omits the image, file name, raw metadata, and diagnostic views.</p>
      </div>
    </section>
  );
}
