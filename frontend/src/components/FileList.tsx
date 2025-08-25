import React from 'react'
import { api } from '../lib/api'
import { Button } from './ui/Button'

type FileRec = {
  id: string
  originalName: string
  mime: string
  size: number
  createdAt: string
}

export default function FileList() {
  const [files, setFiles] = React.useState<FileRec[]>([])
  const [loading, setLoading] = React.useState(true)

  async function load() {
    setLoading(true)
    const data = await api.listFiles()
    setFiles(data.files)
    setLoading(false)
  }
  React.useEffect(() => { load() }, [])

  async function download(f: FileRec) {
    const res = await api.downloadFile(f.id)
    const blob = await res.blob()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = f.originalName
    a.click()
    URL.revokeObjectURL(url)
  }

  if (loading) return <p className="text-slate-500">Loading files…</p>
  if (files.length === 0) return <p className="text-slate-500">No files yet.</p>

  return (
    <div className="overflow-hidden rounded-xl2 border border-slate-200">
      <table className="w-full">
        <thead className="bg-slate-50 text-left text-sm">
          <tr>
            <th className="p-3">Name</th>
            <th className="p-3">Type</th>
            <th className="p-3">Size</th>
            <th className="p-3">Uploaded</th>
            <th className="p-3"></th>
          </tr>
        </thead>
        <tbody>
          {files.map(f => (
            <tr key={f.id} className="border-t border-slate-100">
              <td className="p-3">{f.originalName}</td>
              <td className="p-3 text-sm text-slate-500">{f.mime}</td>
              <td className="p-3 text-sm text-slate-500">{(f.size/1024).toFixed(1)} KB</td>
              <td className="p-3 text-sm text-slate-500">{new Date(f.createdAt).toLocaleString()}</td>
              <td className="p-3 text-right">
                <Button variant="outline" onClick={() => download(f)}>Download</Button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
