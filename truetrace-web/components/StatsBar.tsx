'use client';

import { useEffect, useState } from 'react';

interface Stats {
  totalAnalyses: number;
  authenticCount: number;
  manipulatedCount: number;
  aiGeneratedCount: number;
}

export default function StatsBar() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const controller = new AbortController();
    fetch('/api/stats', { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error('Statistics unavailable');
        return response.json();
      })
      .then(setStats)
      .catch(() => setStats(null))
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });
    return () => controller.abort();
  }, []);

  return (
    <section className="pb-4" aria-label="Recent analysis statistics">
      <div className="stats-grid" aria-live="polite">
        {stats ? (
          [
            ['Images reviewed', stats.totalAnalyses],
            ['No strong signs found', stats.authenticCount],
            ['Possible alteration', stats.manipulatedCount],
            ['Possible AI signals', stats.aiGeneratedCount],
          ].map(([label, value]) => (
            <div key={label} className="stats-item">
              <p className="stats-value">{Number(value).toLocaleString()}</p>
              <p className="report-note">{label}</p>
            </div>
          ))
        ) : (
          <p className="col-span-full report-note">{loading ? 'Loading statistics…' : 'Recent statistics are unavailable.'}</p>
        )}
      </div>
      {stats && <p className="report-note">Statistics cover the last 30 days.</p>}
    </section>
  );
}
