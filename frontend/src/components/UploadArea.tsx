import React from 'react'
import { Button } from './ui/Button'

type Props = { onUpload: (files: File[]) => void }

export default function UploadArea({ onUpload }: Props) {
  const [files, setFiles] = React.useState<File[]>([])
  const inputRef = React.useRef<HTMLInputElement>(null)

  function handleSelect(e: React.ChangeEvent<HTMLInputElement>) {
    const f = Array.from(e.target.files || [])
    setFiles(f)
  }
  function handleUpload() {
    if (files.length === 0) return
    onUpload(files)
    setFiles([])
    if (inputRef.current) inputRef.current.value = ''
  }
  return (
    <div className="flex items-center gap-3">
      <input ref={inputRef} type="file" onChange={handleSelect} multiple className="block w-full text-sm file:mr-4 file:rounded-xl2 file:border-0 file:bg-trust-600 file:text-white file:px-3 file:py-2 file:hover:bg-trust-700 file:cursor-pointer" />
      <Button onClick={handleUpload}>Upload</Button>
    </div>
  )
}
