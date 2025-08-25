import * as React from 'react'
import { motion } from 'framer-motion'

type Props = React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: 'primary' | 'outline'
}

export function Button({ className='', variant='primary', children, ...props }: Props) {
  const base = 'px-4 py-2 rounded-xl2 font-medium shadow-soft transition hover:shadow'
  const styles = variant === 'primary'
    ? 'bg-trust-600 text-white hover:bg-trust-700'
    : 'border border-slate-300 bg-white text-slate-700 hover:bg-slate-50'
  return (
    <motion.button whileTap={{ scale: 0.98 }} className={`${base} ${styles} ${className}`} {...props}>
      {children}
    </motion.button>
  )
}
