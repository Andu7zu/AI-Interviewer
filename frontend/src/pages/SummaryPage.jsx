import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import ReactMarkdown from 'react-markdown'
import { fetchSummary, fetchTopicInsights } from '../api/client'
import SentimentBadge from '../components/SentimentBadge'
import KeywordCloud from '../components/KeywordCloud'
import { ChevronDown, ChevronUp, Download, Loader2, ArrowLeft } from 'lucide-react'

function normalizeSummaryMarkdown(text) {
  if (!text) return ''
  return text
    .replace(/\r\n/g, '\n')
    .replace(/\s*(##\s+\d+\.)/g, '\n\n$1')
    .replace(/\s\*\s/g, '\n- ')
    .trim()
}

export default function SummaryPage() {
  const { interviewId } = useParams()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [transcriptOpen, setTranscriptOpen] = useState(false)
  const [topicInsights, setTopicInsights] = useState(null)

  useEffect(() => {
    fetchSummary(interviewId)
      .then((d) => { setData(d); setLoading(false) })
      .catch((e) => { setError(e.message); setLoading(false) })
  }, [interviewId])

  useEffect(() => {
    if (!data?.topic) return
    fetchTopicInsights(data.topic)
      .then(setTopicInsights)
      .catch(() => setTopicInsights(null))
  }, [data?.topic])

  const handleDownload = () => {
    if (!data) return
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `interview-${interviewId}.json`
    a.click()
    URL.revokeObjectURL(url)
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-32">
        <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-12 text-center">
        <p className="text-red-600 mb-4">{error}</p>
        <Link to="/" className="text-indigo-600 hover:underline text-sm">Start a new interview</Link>
      </div>
    )
  }

  const { topic, summary, analysis, exchanges } = data

  return (
    <div className="max-w-2xl mx-auto px-4 py-8">
      <Link to="/" className="inline-flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 mb-6">
        <ArrowLeft className="w-4 h-4" /> New interview
      </Link>

      <div className="animate-slide-up">
        <h1 className="text-2xl font-bold text-gray-900 mb-1">Interview Summary</h1>
        <p className="text-sm text-gray-500 mb-6">Topic: {topic}</p>

        {/* Sentiment + Keywords */}
        <div className="flex flex-wrap gap-3 items-center mb-6">
          {analysis?.sentiment && (
            <SentimentBadge label={analysis.sentiment.label} score={analysis.sentiment.score} />
          )}
        </div>

        {/* Themes */}
        {analysis?.themes?.length > 0 && (
          <section className="mb-6">
            <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide mb-2">Themes</h2>
            <div className="flex flex-wrap gap-2">
              {analysis.themes.map((t) => (
                <span key={t} className="px-3 py-1 bg-violet-50 text-violet-700 rounded-full text-xs font-medium">
                  {t}
                </span>
              ))}
            </div>
          </section>
        )}

        {/* Keywords */}
        {analysis?.keywords?.length > 0 && (
          <section className="mb-6">
            <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide mb-2">Keywords</h2>
            <KeywordCloud keywords={analysis.keywords} />
          </section>
        )}

        {/* Summary text */}
        <section className="mb-6">
          <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide mb-2">Summary</h2>
          <div className="prose prose-sm max-w-none text-gray-700 leading-relaxed bg-white border border-gray-200 rounded-xl p-5">
            <ReactMarkdown>{normalizeSummaryMarkdown(summary)}</ReactMarkdown>
          </div>
        </section>

        {topicInsights && topicInsights.sample_size > 0 && (
          <section className="mb-6">
            <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide mb-2">Community Insights</h2>
            <div className="bg-white border border-gray-200 rounded-xl p-5 space-y-4">
              <p className="text-sm text-gray-600">
                Based on <span className="font-semibold text-gray-800">{topicInsights.sample_size}</span> completed interviews on this topic.
              </p>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                {Object.entries(topicInsights.sentiment_percentages).map(([label, value]) => (
                  <div key={label} className="rounded-lg border border-gray-200 p-3 text-center">
                    <p className="text-lg font-semibold text-gray-900">{value}%</p>
                    <p className="text-xs uppercase tracking-wide text-gray-500">{label}</p>
                  </div>
                ))}
              </div>
              {topicInsights.top_themes?.length > 0 && (
                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-wide text-gray-600 mb-2">Top Themes</h3>
                  <div className="flex flex-wrap gap-2">
                    {topicInsights.top_themes.slice(0, 4).map((item) => (
                      <span key={item.label} className="px-3 py-1 bg-indigo-50 text-indigo-700 rounded-full text-xs font-medium">
                        {item.label} ({item.percentage}%)
                      </span>
                    ))}
                  </div>
                </div>
              )}
              {topicInsights.top_concerns?.length > 0 && (
                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-wide text-gray-600 mb-2">Top Concerns</h3>
                  <div className="flex flex-wrap gap-2">
                    {topicInsights.top_concerns.slice(0, 4).map((item) => (
                      <span key={item.label} className="px-3 py-1 bg-amber-50 text-amber-700 rounded-full text-xs font-medium">
                        {item.label} ({item.percentage}%)
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </section>
        )}

        {/* Transcript accordion */}
        <section className="mb-8">
          <button
            onClick={() => setTranscriptOpen(!transcriptOpen)}
            className="flex items-center gap-2 text-sm font-semibold text-gray-700 uppercase tracking-wide
                       hover:text-gray-900 transition-colors cursor-pointer"
          >
            Full Transcript
            {transcriptOpen ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </button>
          {transcriptOpen && (
            <div className="mt-3 space-y-3 animate-fade-in">
              {exchanges.map((ex, i) => (
                <div key={i} className="bg-white border border-gray-200 rounded-xl p-4">
                  <p className="text-xs font-medium text-indigo-600 mb-1">Q{i + 1}</p>
                  <p className="text-sm text-gray-800 mb-2">{ex.question}</p>
                  {ex.answer && (
                    <>
                      <p className="text-xs font-medium text-emerald-600 mb-1">Answer</p>
                      <p className="text-sm text-gray-700">{ex.answer}</p>
                    </>
                  )}
                </div>
              ))}
            </div>
          )}
        </section>

        {/* Actions */}
        <div className="flex gap-3">
          <button
            onClick={handleDownload}
            className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg text-sm
                       font-medium text-gray-700 hover:bg-gray-50 transition-colors cursor-pointer"
          >
            <Download className="w-4 h-4" /> Download JSON
          </button>
          <Link
            to="/"
            className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm font-medium
                       hover:bg-indigo-700 transition-colors"
          >
            Start New Interview
          </Link>
        </div>
      </div>
    </div>
  )
}
