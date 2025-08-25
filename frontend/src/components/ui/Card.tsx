import * as React from 'react'

export function Card({ children, className='' }: React.PropsWithChildren<{className?: string}>) {
  return (
    <div className={`bg-white rounded-xl3 shadow-soft border border-slate-200 ${className}`}>
      {children}
    </div>
  )
}

export function CardHeader({ title, subtitle }: { title: string, subtitle?: string }) {
  return (
    <div className="p-5 border-b border-slate-100">
      <h3 className="text-lg font-semibold">{title}</h3>
      {subtitle && <p className="text-sm text-slate-500">{subtitle}</p>}
    </div>
  )
}

export function CardBody({ children, className='' }: React.PropsWithChildren<{className?: string}>) {
  return <div className={`p-5 ${className}`}>{children}</div>
}
