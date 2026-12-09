import React, { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import { listDatasets, detectAnomalies } from '../services/api'
import TimeSeriesChart from '../components/TimeSeriesChart'
import AnomalySummary from '../components/AnomalySummary'
import { Activity, Loader2, AlertTriangle } from 'lucide-react'

export default function AnalysisPage() {
  const { datasetId: paramId } = useParams()
  const [datasets, setDatasets] = useState([])
  const [selectedDataset, setSelectedDataset] = useState(paramId || '')
  const [method, setMethod] = useState('isolation_forest')
  const [sensitivity, setSensitivity] = useState(0.05)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => { listDatasets().then(r => setDatasets(r.datasets || [])).catch(() => {}) }, [])

  const handleAnalyze = async () => {
    if (!selectedDataset) return; setLoading(true); setError(''); setResult(null)
    try { setResult(await detectAnomalies(selectedDataset, method, sensitivity)) }
    catch (err) { setError(err.response?.data?.detail || 'Analysis failed.') }
    finally { setLoading(false) }
  }

  return (
    <div>
      <div className="mb-8"><h1 className="text-3xl font-bold mb-2">Anomaly Detection</h1><p className="text-gray-400">Detect unusual patterns in your time-series data</p></div>
      {/* Controls */}
      <div className="glass-card p-6 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="text-sm text-gray-400 mb-2 block">Dataset</label>
            <select value={selectedDataset} onChange={e => setSelectedDataset(e.target.value)} className="input-field w-full">
              <option value="">Select dataset...</option>
              {datasets.map(ds => <option key={ds.dataset_id} value={ds.dataset_id}>{ds.name}</option>)}
            </select>
          </div>
          <div>
            <label className="text-sm text-gray-400 mb-2 block">Method</label>
            <select value={method} onChange={e => setMethod(e.target.value)} className="input-field w-full">
              <option value="isolation_forest">Isolation Forest</option>
              <option value="zscore">Z-Score</option>
              <option value="iqr">IQR</option>
            </select>
          </div>
          <div>
            <label className="text-sm text-gray-400 mb-2 block">Sensitivity ({(sensitivity * 100).toFixed(0)}%)</label>
            <input type="range" min="0.01" max="0.2" step="0.01" value={sensitivity} onChange={e => setSensitivity(parseFloat(e.target.value))}
              className="w-full mt-2 accent-brand-500" />
          </div>
          <div className="flex items-end">
            <button onClick={handleAnalyze} disabled={!selectedDataset || loading} className="btn-primary w-full flex items-center justify-center gap-2">
              {loading ? <><Loader2 className="w-4 h-4 animate-spin" /> Analyzing...</> : <><Activity className="w-4 h-4" /> Detect Anomalies</>}
            </button>
          </div>
        </div>
      </div>
      {error && <div className="glass-card p-4 mb-6 border border-red-500/20 bg-red-500/5 flex items-center gap-3"><AlertTriangle className="w-5 h-5 text-red-400" /><p className="text-sm text-red-400">{error}</p></div>}
      {/* Results */}
      {result && (
        <div className="space-y-6">
          <AnomalySummary summary={result.summary} method={result.method} />
          <div className="glass-card p-6">
            <h3 className="text-lg font-semibold mb-4">Time Series with Anomalies</h3>
            <TimeSeriesChart data={result.chart_data || []} anomalies={result.anomalies || []} />
          </div>
          {result.anomalies?.length > 0 && (
            <div className="glass-card p-6">
              <h3 className="text-lg font-semibold mb-4">Detected Anomalies ({result.anomaly_count})</h3>
              <div className="space-y-2 max-h-96 overflow-auto">
                {result.anomalies.slice(0, 50).map((a, i) => (
                  <div key={i} className="p-3 bg-gray-800/30 rounded-xl border-l-4 border-red-500/50">
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-sm font-medium">{a.timestamp}</span>
                      <span className="text-xs text-red-400">Score: {a.score}</span>
                    </div>
                    {a.explanation && <p className="text-xs text-gray-400">{a.explanation}</p>}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
