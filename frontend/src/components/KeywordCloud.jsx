export default function KeywordCloud({ keywords }) {
  if (!keywords || keywords.length === 0) return null
  return (
    <div className="flex flex-wrap gap-2">
      {keywords.map((kw) => (
        <span
          key={kw}
          className="px-3 py-1 bg-indigo-50 text-indigo-700 rounded-full text-xs font-medium"
        >
          {kw}
        </span>
      ))}
    </div>
  )
}
