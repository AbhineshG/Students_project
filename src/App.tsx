import { useCallback, useEffect, useState } from 'react';
import type { Opportunity } from './types';
import { loadSampleData } from './data/sampleData';
import { Dashboard } from './components/Dashboard';
import './App.css';

function App() {
  const [data, setData] = useState<Opportunity[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [seed, setSeed] = useState(() => Date.now());

  const fetchData = useCallback(async (nextSeed: number) => {
    setLoading(true);
    setError(null);
    try {
      const opportunities = await loadSampleData({
        count: 487,
        seed: nextSeed,
      });
      setData(opportunities);
    } catch {
      setError('Failed to load sample data. Please try again.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData(seed);
  }, [fetchData, seed]);

  const handleRefresh = () => {
    setSeed(Date.now());
  };

  return (
    <div className="app">
      <header className="app-header">
        <div>
          <h1>Sales Performance Dashboard</h1>
          <p className="subtitle">Dynamically loaded sample opportunity data</p>
        </div>
        <button type="button" className="refresh-btn" onClick={handleRefresh} disabled={loading}>
          {loading ? 'Loading…' : 'Refresh Data'}
        </button>
      </header>

      <main className="app-main">
        {loading && (
          <div className="loading-state">
            <div className="spinner" />
            <p>Loading sample data…</p>
          </div>
        )}

        {error && (
          <div className="error-state">
            <p>{error}</p>
            <button type="button" onClick={() => setSeed(Date.now())}>Retry</button>
          </div>
        )}

        {!loading && !error && data.length > 0 && <Dashboard data={data} />}
      </main>
    </div>
  );
}

export default App;
