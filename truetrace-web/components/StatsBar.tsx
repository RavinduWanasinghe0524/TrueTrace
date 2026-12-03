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

  useEffect(() => {
    const controller = new AbortController();
    fetch('/api/stats', { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error('Statistics unavailable');
        return response.json();
      })
      .then(setStats)
      .catch(() => setStats(null));
    return () => controller.abort();
  }, []);

  return (
    <section className="relative z-10 py-8 px-4" aria-label="Recent analysis statistics">
      <div className="max-w-5xl mx-auto grid grid-cols-2 md:grid-cols-4 gap-4">
        {stats ? (
          [
            ['Images reviewed', stats.totalAnalyses],
            ['No strong signs found', stats.authenticCount],
            ['Possible alteration', stats.manipulatedCount],
            ['Possible AI signals', stats.aiGeneratedCount],
          ].map(([label, value]) => (
            <div key={label} className="glass rounded-2xl p-5 text-center">
              <p className="text-2xl font-bold text-white">{Number(value).toLocaleString()}</p>
              <p className="text-xs text-slate-400">{label}</p>
            </div>
          ))
        ) : (
          <p className="col-span-full text-center text-sm text-slate-400">Recent statistics are unavailable.</p>
        )}
      </div>
      <p className="text-center text-xs text-slate-500 mt-3">Statistics cover the last 30 days.</p>
    </section>
  );
}
