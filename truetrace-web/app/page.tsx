'use client';

import { useEffect, useRef, useState } from 'react';
import AnalysisResults from '@/components/AnalysisResults';
import FileUpload from '@/components/FileUpload';
import StatsBar from '@/components/StatsBar';
import type { AnalysisResult, InvestigationPurpose } from '@/lib/types';

export default function Home() {
  const [pending, setPending] = useState(false);
  const [report, setReport] = useState<{ result: AnalysisResult; purpose: InvestigationPurpose } | null>(null);
  const [error, setError] = useState('');
  const [showStats, setShowStats] = useState(false);
  const returnToUpload = useRef(false);
  const busy = useRef(false);

  useEffect(() => {
    if (report) document.getElementById('report-heading')?.focus();
    else if (returnToUpload.current) {
      returnToUpload.current = false;
      document.getElementById('upload-heading')?.focus();
    }
  }, [report]);

  async function analyze(file: File, purpose: InvestigationPurpose) {
    if (busy.current) return;
    busy.current = true;
    setPending(true);
    setError('');
    try {
      const data = new FormData();
      data.append('image', file);
      const response = await fetch('/api/analyze', { method: 'POST', body: data });
      const body = await response.json();
      if (!response.ok) throw new Error(body.error || 'Analysis failed. Please try again.');
      setReport({ result: body, purpose });
    } catch (err) {
      setError(err instanceof Error && !(err instanceof SyntaxError) && !(err instanceof TypeError)
        ? err.message : 'The analysis service could not be reached. Please try again.');
    } finally {
      busy.current = false;
      setPending(false);
    }
  }

  return (
    <>
      <a className="skip-link" href="#main-content">Skip to content</a>
      <header className="masthead">
        <div className="shell masthead-inner">
          <a className="brand" href={report ? '#report-heading' : '#upload-heading'}>
            <span className="brand-mark" aria-hidden="true">
              <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6"><circle cx="10.5" cy="10.5" r="5.5" /><path d="m15 15 4.5 4.5M8 10.5h5m-2.5-2.5v5" /></svg>
            </span>
            TrueTrace
          </a>
          <nav aria-label="Main navigation">
            <a href="#how-it-works">How it works</a>
            <a href="#privacy">Privacy</a>
          </nav>
        </div>
      </header>

      <main id="main-content" className="shell" tabIndex={-1}>
        {report ? (
          <div className="report-layout">
            <AnalysisResults {...report} />
            <button className="button button-secondary" type="button" onClick={() => {
              returnToUpload.current = true;
              setReport(null);
            }}>Check another image</button>
          </div>
        ) : (
          <div className="workbench">
            <div className="intro">
              <p className="eyebrow">Image investigation</p>
              <h1>Check an image.<br />{' '}Review the evidence.</h1>
              <p className="intro-copy">Look for signs of editing or AI generation in a product photo, a damage claim, or a receipt.</p>
              <div className="intro-note">
                <span className="note-rule" aria-hidden="true" />
                <p>Use the findings to decide what to verify next. The image checks can miss edits or flag ordinary processing.</p>
              </div>
            </div>
            <FileUpload onAnalyze={analyze} pending={pending} error={error} />
          </div>
        )}

        <div className="reference-grid">
          <section id="how-it-works" aria-labelledby="checks-heading">
            <h2 id="checks-heading">What TrueTrace checks</h2>
            <p>Image checks look at file metadata, compression, noise, and repeated patterns. Content Credentials can provide a separate record of how a file was created or edited.</p>
          </section>
          <section id="privacy" aria-labelledby="privacy-heading">
            <h2 id="privacy-heading">What we keep</h2>
            <p>The uploaded file is processed without saving it. A cached report may remain for up to 24 hours. Anonymous statistics expire after 30 days.</p>
          </section>
        </div>
        {!report && (
          <details className="site-stats" onToggle={(event) => setShowStats(event.currentTarget.open)}>
            <summary>Recent analysis statistics</summary>
            {showStats && <StatsBar />}
          </details>
        )}
      </main>
      <footer className="shell site-footer">
        <span>TrueTrace by IronLogix</span>
        <a href="mailto:support@ironlogix.com">Contact support</a>
      </footer>
    </>
  );
}
