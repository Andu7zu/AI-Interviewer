import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { fetchTopics, startInterview } from '../api/client'
import TopicCard from '../components/TopicCard'
import { ArrowRight, Loader2 } from 'lucide-react'

export default function TopicSelectPage() {
  const [topics, setTopics] = useState([])
  const [custom, setCustom] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const navigate = useNavigate()

  useEffect(() => {
    fetchTopics()
      .then(setTopics)
      .catch(() => setTopics([]))
  }, [])

  const handleStart = async (topic) => {
    setLoading(true)
    setError(null)
    try {
      const data = await startInterview(topic)
      navigate(`/interview/${data.interview_id}`)
    } catch (err) {
      setError(err.message)
      setLoading(false)
    }
  }

  const handleCustomSubmit = (e) => {
    e.preventDefault()
    if (custom.trim()) handleStart(custom.trim())
  }

  return (
    <div className="max-w-4xl mx-auto px-4 py-12">
      <div className="text-center mb-10 animate-fade-in">
        <h1 className="text-3xl font-bold text-gray-900 mb-3">
          What would you like to discuss?
        </h1>
        <p className="text-gray-500 max-w-lg mx-auto">
          Choose a topic below or enter your own. We'll conduct a short AI-powered interview
          to explore your perspective.
        </p>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700 text-center">
          {error}
        </div>
      )}

      {loading ? (
        <div className="flex flex-col items-center justify-center py-20 gap-3 text-gray-500">
          <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
          <p className="text-sm">Preparing your interview...</p>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-10">
            {topics.map((t) => (
              <TopicCard key={t.id} topic={t} onClick={() => handleStart(t.title)} />
            ))}
          </div>

          <div className="max-w-xl mx-auto">
            <div className="relative">
              <div className="absolute inset-0 flex items-center" aria-hidden="true">
                <div className="w-full border-t border-gray-200" />
              </div>
              <div className="relative flex justify-center">
                <span className="bg-gray-50 px-4 text-sm text-gray-400">or enter your own topic</span>
              </div>
            </div>

            <form onSubmit={handleCustomSubmit} className="mt-6 flex gap-3">
              <textarea
                value={custom}
                onChange={(e) => {
                  setCustom(e.target.value)
                  e.target.style.height = '48px'
                  e.target.style.height = `${Math.min(e.target.scrollHeight, 128)}px`
                }}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault()
                    e.currentTarget.form?.requestSubmit()
                  }
                }}
                placeholder="e.g. The future of healthcare..."
                rows={1}
                className="flex-1 px-4 py-3 rounded-xl border border-gray-300 focus:border-indigo-400
                           focus:ring-2 focus:ring-indigo-100 outline-none text-sm transition-all resize-none
                           max-h-32 overflow-y-auto break-all"
                style={{ height: '48px' }}
              />
              <button
                type="submit"
                disabled={!custom.trim()}
                className="px-5 py-3 bg-indigo-600 text-white rounded-xl font-medium text-sm
                           hover:bg-indigo-700 disabled:opacity-40 disabled:cursor-not-allowed
                           transition-colors flex items-center gap-2 self-end"
              >
                Start <ArrowRight className="w-4 h-4" />
              </button>
            </form>
          </div>
        </>
      )}
    </div>
  )
}
