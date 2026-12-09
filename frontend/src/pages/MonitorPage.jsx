import React, { useState, useEffect } from 'react'
import { listDatasets, listMonitors, createMonitor, toggleMonitor, deleteMonitor } from '../services/api'
import { Bell, Plus, Power, Trash2, Activity } from 'lucide-react'

export default function MonitorPage() {
  const [datasets, setDatasets] = useState([])
  const [monitors, setMonitors] = useState([])
  const [showCreate, setShowCreate] = useState(false)
  const [form, setForm] = useState({ dataset_id: '', name: '', schedule: 'daily', method: 'isolation_forest', sensitivity: 0.05, alert_threshold: 5 })

  useEffect(() => {
    listDatasets().then(r => setDatasets(r.datasets || [])).catch(() => {})
    listMonitors().then(r => setMonitors(r.monitors || [])).catch(() => {})
  }, [])

  const handleCreate = async () => {
    if (!form.dataset_id || !form.name) return
    const m = await createMonitor(form)
    setMonitors(prev => [...prev, m]); setShowCreate(false)
  }

  const handleToggle = async (id) => {
    const updated = await toggleMonitor(id)
    setMonitors(prev => prev.map(m => m.monitor_id === id ? updated : m))
  }

  const handleDelete = async (id) => {
    await deleteMonitor(id)
    setMonitors(prev => prev.filter(m => m.monitor_id !== id))
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div><h1 className="text-3xl font-bold mb-2">Monitoring</h1><p className="text-gray-400">Configure scheduled anomaly detection</p></div>
        <button onClick={() => setShowCreate(!showCreate)} className="btn-primary flex items-center gap-2"><Plus className="w-4 h-4" /> New Monitor</button>
      </div>
      {showCreate && (
        <div className="glass-card p-6 mb-6">
          <h3 className="text-lg font-semibold mb-4">Create Monitor</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
            <div><label className="text-sm text-gray-400 mb-2 block">Name</label><input value={form.name} onChange={e => setForm({...form, name: e.target.value})} className="input-field w-full" placeholder="My Monitor" /></div>
            <div><label className="text-sm text-gray-400 mb-2 block">Dataset</label>
              <select value={form.dataset_id} onChange={e => setForm({...form, dataset_id: e.target.value})} className="input-field w-full">
                <option value="">Select...</option>{datasets.map(ds => <option key={ds.dataset_id} value={ds.dataset_id}>{ds.name}</option>)}
              </select>
            </div>
            <div><label className="text-sm text-gray-400 mb-2 block">Schedule</label>
              <select value={form.schedule} onChange={e => setForm({...form, schedule: e.target.value})} className="input-field w-full">
                <option value="hourly">Hourly</option><option value="daily">Daily</option><option value="weekly">Weekly</option>
              </select>
            </div>
          </div>
          <button onClick={handleCreate} className="btn-primary">Create Monitor</button>
        </div>
      )}
      {monitors.length === 0 ? (
        <div className="glass-card p-12 text-center"><Bell className="w-16 h-16 text-gray-700 mx-auto mb-4" /><p className="text-xl text-gray-500">No monitors configured</p></div>
      ) : (
        <div className="space-y-4">{monitors.map(m => (
          <div key={m.monitor_id} className="glass-card p-6 flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className={`w-3 h-3 rounded-full ${m.enabled ? 'bg-green-500 animate-pulse' : 'bg-gray-600'}`} />
              <div>
                <p className="font-medium">{m.name}</p>
                <p className="text-sm text-gray-500">{m.schedule} · {m.method?.replace('_', ' ')} · Sensitivity: {(m.sensitivity * 100).toFixed(0)}%</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <button onClick={() => handleToggle(m.monitor_id)} className={`p-2 rounded-lg transition-all ${m.enabled ? 'bg-green-500/20 text-green-400' : 'bg-gray-800 text-gray-500'}`}><Power className="w-4 h-4" /></button>
              <button onClick={() => handleDelete(m.monitor_id)} className="p-2 rounded-lg bg-gray-800 text-gray-500 hover:text-red-400 hover:bg-red-500/10 transition-all"><Trash2 className="w-4 h-4" /></button>
            </div>
          </div>
        ))}</div>
      )}
    </div>
  )
}
