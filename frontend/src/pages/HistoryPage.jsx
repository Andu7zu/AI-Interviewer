import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { fetchInterviews } from '../api/client'
import SentimentBadge from '../components/SentimentBadge'
import { Loader2, MessageSquare, Clock } from 'lucide-react'

function formatDate(iso) {
  return new Date(iso).toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

const STATUS_STYLES = {
  completed: 'bg-emerald-100 text-emerald-700',
  in_progress: 'bg-blue-100 text-blue-700',
  planning: 'bg-gray-100 text-gray-600',
  summarizing: 'bg-amber-100 text-amber-700',
}

export default function HistoryPage() {
  const [interviews, setInterviews] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchInterviews()
      .then(setInterviews)
      .catch(() => setInterviews([]))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center py-32">
        <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
      </div>
    )
  }

  if (interviews.length === 0) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-20 text-center">
        <MessageSquare className="w-12 h-12 text-gray-300 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-700 mb-2">No interviews yet</h2>
        <p className="text-gray-500 mb-6 text-sm">Start your first interview to see it here.</p>
        <Link
          to="/"
          className="inline-block px-5 py-2.5 bg-indigo-600 text-white rounded-lg text-sm font-medium
                     hover:bg-indigo-700 transition-colors"
        >
          Start Interview
        </Link>
      </div>
    )
  }

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Interview History</h1>
      <div className="space-y-3">
        {interviews.map((iv) => (
          <Link
            key={iv.id}
            to={iv.status === 'completed' ? `/summary/${iv.id}` : `/interview/${iv.id}`}
            className="block bg-white border border-gray-200 rounded-xl p-5 hover:border-indigo-300
                       hover:shadow-sm transition-all group"
          >
            <div className="flex items-start justify-between">
              <div>
                <h3 className="font-semibold text-gray-900 group-hover:text-indigo-600 transition-colors">
                  {iv.topic}
                </h3>
                <div className="flex items-center gap-3 mt-2 text-xs text-gray-500">
                  <span className="flex items-center gap-1">
                    <Clock className="w-3 h-3" />
                    {formatDate(iv.created_at)}
                  </span>
                  <span>{iv.question_count} questions</span>
                </div>
              </div>
              <div className="flex items-center gap-2">
                {iv.sentiment && <SentimentBadge label={iv.sentiment} />}
                <span className={`px-2.5 py-0.5 rounded-full text-xs font-medium ${STATUS_STYLES[iv.status] || ''}`}>
                  {iv.status.replace('_', ' ')}
                </span>
              </div>
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}
