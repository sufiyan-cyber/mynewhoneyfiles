import React from 'react'
import { api } from '../lib/api'
import UploadArea from '../components/UploadArea'
import FileList from '../components/FileList'
import AlertsPanel from '../components/AlertsPanel'
import { Button } from '../components/ui/Button'

export default function Dashboard() {
  const [me, setMe] = React.useState<any>(null)

  async function loadMe() {
    try {
      const data = await api.me()
      setMe(data)
    } catch {
      window.location.href = '/'
    }
  }
  React.useEffect(() => { loadMe() }, [])

  async function doLogout() {
    await api.logout()
    window.location.href = '/'
  }

  async function onUpload(files: File[]) {
    await api.uploadFiles(files)
    window.location.reload()
  }

  if (!me) return null

  return (
    <div className="container py-6 space-y-8">
      <header className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          {me.picture && <img src={me.picture} className="w-10 h-10 rounded-full border border-slate-200" />}
          <div>
            <div className="font-semibold">Welcome, {me.name || me.email}</div>
            <div className="text-xs text-slate-500">{me.role}</div>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {me.role === 'ADMIN' && <a href="/admin" className="text-trust-700 underline">Admin</a>}
          <Button variant="outline" onClick={doLogout}>Logout</Button>
        </div>
      </header>

      <section className="grid md:grid-cols-3 gap-6">
        <div className="md:col-span-2 space-y-4">
          <h2 className="text-lg font-semibold">Your Files</h2>
          <UploadArea onUpload={onUpload} />
          <FileList />
        </div>
        <div className="space-y-4">
          <h2 className="text-lg font-semibold">Intrusion Alerts</h2>
          <AlertsPanel />
        </div>
      </section>
    </div>
  )
}
