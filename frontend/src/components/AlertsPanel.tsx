import React from 'react'
import { api } from '../lib/api'

type Intrusion = {
  id: string
  createdAt: string
  ip?: string
  userAgent?: string
  file: { originalName: string }
}

export default function AlertsPanel() {
  const [items, setItems] = React.useState<Intrusion[]>([])

  async function load() {
    const data = await api.listIntrusions()
    setItems(data.intrusions)
  }
  React.useEffect(() => { load() }, [])

  if (items.length === 0) return <p className="text-slate-500">No intrusion alerts.</p>
  return (
    <div className="space-y-3">
      {items.map((it) => (
        <div key={it.id} className="bg-red-50 border border-red-200 rounded-xl2 p-3">
          <div className="text-sm">
            <strong>Honey File Accessed:</strong> {it.file.originalName}
          </div>
          <div className="text-xs text-slate-600">
            Time: {new Date(it.createdAt).toLocaleString()} • IP: {it.ip || 'N/A'} • UA: {it.userAgent || 'N/A'}
          </div>
        </div>
      ))}
    </div>
  )
}
