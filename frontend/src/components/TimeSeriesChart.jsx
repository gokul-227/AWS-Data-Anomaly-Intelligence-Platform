import React, { useRef, useEffect } from 'react'
import {
  Chart as ChartJS, CategoryScale, LinearScale, PointElement,
  LineElement, Title, Tooltip, Legend, Filler
} from 'chart.js'
import { Line } from 'react-chartjs-2'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend, Filler)

export default function TimeSeriesChart({ data, anomalies }) {
  if (!data || data.length === 0) return <p className="text-gray-500 text-center py-8">No data to display</p>

  const anomalySet = new Set(anomalies?.map(a => a.index) || [])
  const labels = data.map(d => d.timestamp || d.index)

  // Get first numeric key that isn't index/is_anomaly/score/timestamp
  const valueKeys = Object.keys(data[0] || {}).filter(k => !['index', 'is_anomaly', 'score', 'timestamp'].includes(k))
  const primaryKey = valueKeys[0] || 'value'

  const values = data.map(d => d[primaryKey] || 0)
  const pointColors = data.map((d, i) => anomalySet.has(d.index ?? i) ? '#ef4444' : 'transparent')
  const pointRadii = data.map((d, i) => anomalySet.has(d.index ?? i) ? 6 : 0)

  const chartData = {
    labels,
    datasets: [
      {
        label: primaryKey,
        data: values,
        borderColor: '#a78bfa',
        backgroundColor: 'rgba(167, 139, 250, 0.1)',
        fill: true,
        tension: 0.4,
        pointBackgroundColor: pointColors,
        pointBorderColor: pointColors,
        pointRadius: pointRadii,
        pointHoverRadius: 8,
      },
    ],
  }

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { labels: { color: '#9ca3af' } },
      tooltip: { backgroundColor: '#1f2937', borderColor: '#374151', borderWidth: 1, titleColor: '#f3f4f6', bodyColor: '#d1d5db' },
    },
    scales: {
      x: { ticks: { color: '#6b7280', maxTicksLimit: 20 }, grid: { color: '#1f2937' } },
      y: { ticks: { color: '#6b7280' }, grid: { color: '#1f2937' } },
    },
  }

  return <div style={{ height: 350 }}><Line data={chartData} options={options} /></div>
}
