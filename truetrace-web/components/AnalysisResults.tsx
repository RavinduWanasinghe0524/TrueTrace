'use client';

import { AnalysisResult, InvestigationPurpose } from '@/lib/types';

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
    <section className="relative z-10 mx-auto max-w-3xl space-y-6 px-4 py-10 text-slate-100" aria-labelledby="report-heading">
      <header className="rounded-2xl border border-white/15 bg-slate-950/75 p-6 sm:p-8">
        <p className="mb-2 text-xs font-semibold uppercase tracking-widest text-cyan-300">Investigation report</p>
        <h1 id="report-heading" className="text-2xl font-bold sm:text-3xl">{origin}</h1>
        <p className="mt-4 text-sm text-slate-300"><strong className="text-white">Claim being checked:</strong> {context.claim}</p>
        <p className="mt-3 leading-relaxed text-slate-200"><strong>Image checks: {result.verdict || 'Inconclusive'}.</strong> {result.summary || 'The image checks did not establish a reliable conclusion.'}</p>
        <p className="mt-4 text-sm text-amber-200">This finding is not a probability or proof of origin.</p>
      </header>

      <div>
        <h2 className="mb-3 text-xl font-semibold">Evidence to review</h2>
        {!evidence.length && <p className="rounded-xl border border-white/15 bg-slate-950/70 p-5 text-sm text-slate-300">The checks did not produce a usable supporting signal. Try an original image.</p>}
        <div className="grid gap-3">
          {evidence.map((item) => {
            const visual = item.detector === 'ELA' ? result.debugImages?.ela : item.detector === 'Noise Variance' ? result.debugImages?.noiseMap : undefined;
            return (
              <article key={item.detector} className="rounded-xl border border-white/15 bg-slate-950/70 p-5">
                <p className="text-xs font-semibold uppercase tracking-wide text-cyan-300">{item.detector}</p>
                <h3 className="mt-2 font-semibold">{item.result === 'Pass' ? 'No strong irregularity from this check' : signals[item.detector]?.finding || 'A signal needs review'}</h3>
                <p className="mt-3 text-sm text-slate-300"><strong className="text-white">Alternative explanation:</strong> {signals[item.detector]?.alternative || 'The check is not conclusive on its own.'}</p>
                <p className="mt-2 text-sm text-slate-300"><strong className="text-white">Evidence region:</strong> Whole image. This check does not identify a precise edit location.</p>
                {visual && <figure className="mt-4 max-w-sm"><img src={visual} alt={`${item.detector} diagnostic view of the uploaded image`} className="w-full rounded-lg border border-white/15" /><figcaption className="mt-2 text-xs text-slate-400">Diagnostic view. Bright or uneven areas alone do not establish an edit.</figcaption></figure>}
              </article>
            );
          })}
        </div>
      </div>

      <section className="rounded-xl border border-white/15 bg-slate-950/70 p-5" aria-labelledby="provenance-heading">
        <h2 id="provenance-heading" className="text-lg font-semibold">Content Credentials</h2>
        <p className="mt-2 text-sm text-slate-300">{provenance.message}</p>
        <p className="mt-2 text-xs text-slate-400">This provenance check is separate from the image checks. Missing credentials do not prove manipulation; valid credentials do not prove the pictured claim is true.</p>
      </section>

      <section className="rounded-xl border border-cyan-400/25 bg-cyan-400/5 p-5" aria-labelledby="next-heading">
        <h2 id="next-heading" className="text-lg font-semibold">Recommended next step</h2>
        <p className="mt-2 text-sm leading-relaxed text-slate-200">{context.next}</p>
      </section>

      <details className="rounded-xl border border-white/15 bg-slate-950/70 p-5">
        <summary className="cursor-pointer font-semibold focus-visible:outline focus-visible:outline-2 focus-visible:outline-cyan-400">Full detector details</summary>
        <p className="mt-3 text-xs text-slate-400">Detector scores are uncalibrated internal signals, not probabilities.</p>
        <div className="mt-4 space-y-3">
          {result.results.map((item) => <div key={item.detector} className="border-t border-white/10 pt-3 text-sm"><strong>{item.detector} · {item.result}</strong><p className="mt-1 whitespace-pre-wrap text-slate-300">{item.details}</p></div>)}
        </div>
      </details>

      <div>
        <button type="button" onClick={downloadReport} className="rounded-lg border border-white/25 px-5 py-3 text-sm font-semibold hover:bg-white/10 focus-visible:outline focus-visible:outline-2 focus-visible:outline-cyan-400">Download redacted text report</button>
        <p className="mt-2 text-xs text-slate-400">Created on your device. The download omits the image, file name, raw metadata, and diagnostic views. You control the downloaded copy.</p>
      </div>
    </section>
  );
}
