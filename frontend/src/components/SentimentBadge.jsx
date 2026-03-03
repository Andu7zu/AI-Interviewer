const STYLES = {
  positive: 'bg-emerald-100 text-emerald-700',
  negative: 'bg-red-100 text-red-700',
  neutral:  'bg-gray-100 text-gray-700',
  mixed:    'bg-amber-100 text-amber-700',
}

export default function SentimentBadge({ label, score }) {
  const cls = STYLES[label] || STYLES.neutral
  return (
    <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium ${cls}`}>
      {label.charAt(0).toUpperCase() + label.slice(1)}
      {score != null && <span className="opacity-70">({Math.round(score * 100)}%)</span>}
    </span>
  )
}
