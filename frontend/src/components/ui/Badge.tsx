export function Badge({ label }: { label: string }) {
  return <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-trust-100 text-trust-700">{label}</span>
}
