import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { listDatasets, getAnalysisHistory } from '../services/api'
import { Activity, Upload, AlertTriangle, Database, TrendingUp, Shield } from 'lucide-react'

export default function DashboardPage() {
  const [datasets, setDatasets] = useState([])
  const [analyses, setAnalyses] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([listDatasets(), getAnalysisHistory()])
      .then(([ds, an]) => { setDatasets(ds.datasets || []); setAnalyses(an.analyses || []) })
      .catch(() => {}).finally(() => setLoading(false))
  }, [])

  const totalAnomalies = analyses.reduce((s, a) => s + (a.anomaly_count || 0), 0)
  const stats = [
    { label: 'Datasets', value: datasets.length, icon: Database, color: 'from-brand-500 to-purple-500' },
    { label: 'Analyses', value: analyses.length, icon: Activity, color: 'from-blue-500 to-cyan-500' },
    { label: 'Anomalies Found', value: totalAnomalies, icon: AlertTriangle, color: 'from-red-500 to-orange-500' },
    { label: 'Detection Rate', value: analyses.length ? `${(analyses.reduce((s, a) => s + (a.anomaly_percentage || 0), 0) / analyses.length).toFixed(1)}%` : '—', icon: TrendingUp, color: 'from-green-500 to-emerald-500' },
  ]

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Dashboard</h1>
        <p className="text-gray-400">Anomaly detection overview</p>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {stats.map(({ label, value, icon: Icon, color }) => (
          <div key={label} className="glass-card p-6">
            <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${color} flex items-center justify-center mb-4`}>
              <Icon className="w-5 h-5 text-white" />
            </div>
            <p className="text-2xl font-bold">{loading ? '—' : value}</p>
            <p className="text-sm text-gray-400">{label}</p>
          </div>
        ))}
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-card p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold">Recent Datasets</h2>
            <Link to="/upload" className="text-sm text-brand-400 hover:text-brand-300">Upload →</Link>
          </div>
          {datasets.length === 0 ? (
            <div className="text-center py-8"><Database className="w-12 h-12 text-gray-700 mx-auto mb-3" /><p className="text-gray-500">No datasets yet</p></div>
          ) : (
            <div className="space-y-3">{datasets.slice(0, 5).map(ds => (
              <div key={ds.dataset_id} className="flex items-center justify-between p-3 bg-gray-800/30 rounded-xl">
                <div><p className="text-sm font-medium">{ds.name}</p><p className="text-xs text-gray-500">{ds.row_count?.toLocaleString()} rows · {ds.value_columns?.length} metrics</p></div>
                <Link to={`/analysis/${ds.dataset_id}`} className="text-xs text-brand-400 hover:text-brand-300">Analyze →</Link>
              </div>
            ))}</div>
          )}
        </div>
        <div className="glass-card p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold">Recent Analyses</h2>
            <Link to="/analysis" className="text-sm text-brand-400 hover:text-brand-300">View All →</Link>
          </div>
          {analyses.length === 0 ? (
            <div className="text-center py-8"><Shield className="w-12 h-12 text-gray-700 mx-auto mb-3" /><p className="text-gray-500">No analyses yet</p></div>
          ) : (
            <div className="space-y-3">{analyses.slice(0, 5).map(a => (
              <div key={a.analysis_id} className="p-3 bg-gray-800/30 rounded-xl">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-sm font-medium">{a.method?.replace('_', ' ')}</span>
                  <span className={`text-xs px-2 py-0.5 rounded-full ${a.anomaly_count > 0 ? 'bg-red-500/20 text-red-400' : 'bg-green-500/20 text-green-400'}`}>
                    {a.anomaly_count} anomalies
                  </span>
                </div>
                <p className="text-xs text-gray-500">{a.total_points} points · {a.anomaly_percentage}% anomalous</p>
              </div>
            ))}</div>
          )}
        </div>
      </div>
    </div>
  )
}
