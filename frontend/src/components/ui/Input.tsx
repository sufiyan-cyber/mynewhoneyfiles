import * as React from 'react'

export function Input(props: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      {...props}
      className={`w-full px-3 py-2 border border-slate-300 rounded-xl2 focus:outline-none focus:ring-2 focus:ring-trust-300 ${props.className || ''}`}
    />
  )
}
