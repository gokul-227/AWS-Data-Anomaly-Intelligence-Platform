import React from 'react'
import { AlertTriangle, CheckCircle2, Activity, TrendingUp } from 'lucide-react'

export default function AnomalySummary({ summary, method }) {
  if (!summary) return null
  const { total_points, anomaly_count, anomaly_percentage, severity_distribution } = summary

  const cards = [
    { label: 'Total Points', value: total_points?.toLocaleString(), icon: Activity, color: 'text-blue-400' },
    { label: 'Anomalies', value: anomaly_count, icon: AlertTriangle, color: anomaly_count > 0 ? 'text-red-400' : 'text-green-400' },
    { label: 'Anomaly Rate', value: `${anomaly_percentage}%`, icon: TrendingUp, color: 'text-purple-400' },
    { label: 'Status', value: anomaly_count === 0 ? 'Healthy' : 'Anomalies Detected', icon: CheckCircle2, color: anomaly_count === 0 ? 'text-green-400' : 'text-orange-400' },
  ]

  return (
    <div>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {cards.map(({ label, value, icon: Icon, color }) => (
          <div key={label} className="glass-card p-4 text-center">
            <Icon className={`w-6 h-6 ${color} mx-auto mb-2`} />
            <p className="text-xl font-bold">{value}</p>
            <p className="text-xs text-gray-500">{label}</p>
          </div>
        ))}
      </div>
      {severity_distribution && anomaly_count > 0 && (
        <div className="glass-card p-4 mt-4">
          <p className="text-sm text-gray-400 mb-2">Severity Distribution</p>
          <div className="flex gap-4">
            <span className="text-xs"><span className="inline-block w-2 h-2 rounded-full bg-red-500 mr-1" /> High: {severity_distribution.high}</span>
            <span className="text-xs"><span className="inline-block w-2 h-2 rounded-full bg-orange-500 mr-1" /> Medium: {severity_distribution.medium}</span>
            <span className="text-xs"><span className="inline-block w-2 h-2 rounded-full bg-yellow-500 mr-1" /> Low: {severity_distribution.low}</span>
          </div>
        </div>
      )}
    </div>
  )
}
