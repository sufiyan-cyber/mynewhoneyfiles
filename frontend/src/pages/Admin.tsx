import React from 'react'
import { api } from '../lib/api'

type Row = {
  id: string
  createdAt: string
  ip?: string
  userAgent?: string
  user: { email: string }
  file: { originalName: string }
}

export default function Admin() {
  const [rows, setRows] = React.useState<Row[]>([])

  async function load() {
    try {
      const me = await api.me()
      if (me.role !== 'ADMIN') {
        window.location.href = '/app'
        return
      }
      const res = await fetch(`${(import.meta as any).env.VITE_API_BASE}/api/admin/intrusions`, { credentials: 'include' })
      if (!res.ok) throw new Error('Failed')
      const data = await res.json()
      setRows(data.intrusions)
    } catch {
      window.location.href = '/'
    }
  }
  React.useEffect(() => { load() }, [])

  return (
    <div className="container py-6">
      <h1 className="text-xl font-semibold mb-4">Admin • Intrusion Logs</h1>
      {rows.length === 0 ? (
        <p className="text-slate-500">No intrusions logged.</p>
      ) : (
        <div className="overflow-hidden rounded-xl2 border border-slate-200">
          <table className="w-full">
            <thead className="bg-slate-50 text-left text-sm">
              <tr>
                <th className="p-3">Time</th>
                <th className="p-3">User</th>
                <th className="p-3">File</th>
                <th className="p-3">IP</th>
                <th className="p-3">User Agent</th>
              </tr>
            </thead>
            <tbody>
              {rows.map(r => (
                <tr key={r.id} className="border-t border-slate-100">
                  <td className="p-3 text-sm">{new Date(r.createdAt).toLocaleString()}</td>
                  <td className="p-3 text-sm">{r.user.email}</td>
                  <td className="p-3 text-sm">{r.file.originalName}</td>
                  <td className="p-3 text-sm">{r.ip || 'N/A'}</td>
                  <td className="p-3 text-xs">{r.userAgent || 'N/A'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
