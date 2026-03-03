import { useState, useEffect, useRef } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { fetchInterview, submitAnswer } from '../api/client'
import ChatBubble from '../components/ChatBubble'
import ProgressBar from '../components/ProgressBar'
import TypingIndicator from '../components/TypingIndicator'
import { Send, Loader2 } from 'lucide-react'

export default function InterviewPage() {
  const { interviewId } = useParams()
  const navigate = useNavigate()
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [questionNum, setQuestionNum] = useState(1)
  const [totalQ, setTotalQ] = useState(5)
  const [done, setDone] = useState(false)
  const [loading, setLoading] = useState(true)
  const scrollRef = useRef(null)
  const inputRef = useRef(null)

  useEffect(() => {
    fetchInterview(interviewId)
      .then((iv) => {
        const msgs = []
        iv.exchanges.forEach((ex) => {
          msgs.push({ role: 'ai', text: ex.question })
          if (ex.answer) msgs.push({ role: 'user', text: ex.answer })
        })
        setMessages(msgs)
        setQuestionNum(iv.current_question_index + 1)
        setTotalQ(iv.planned_questions.length)
        if (iv.status === 'completed' || iv.status === 'summarizing') {
          setDone(true)
        }
        setLoading(false)
      })
      .catch(() => {
        navigate('/')
      })
  }, [interviewId, navigate])

  useEffect(() => {
    scrollRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, submitting])

  useEffect(() => {
    if (!loading && !done && !submitting) {
      inputRef.current?.focus({ preventScroll: true })
    }
  }, [loading, done, submitting, messages.length])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!input.trim() || submitting) return
    const text = input.trim()
    setInput('')
    if (inputRef.current) inputRef.current.style.height = '44px'
    setMessages((prev) => [...prev, { role: 'user', text }])
    setSubmitting(true)

    try {
      const data = await submitAnswer(interviewId, text)
      setQuestionNum(data.question_number)
      setTotalQ(data.total_questions)
      if (data.is_complete) {
        setDone(true)
        setTimeout(() => navigate(`/summary/${interviewId}`), 1200)
      } else {
        setMessages((prev) => [...prev, { role: 'ai', text: data.question }])
      }
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: 'ai', text: 'Sorry, something went wrong. Please try again.' },
      ])
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-32">
        <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
      </div>
    )
  }

  return (
    <div className="max-w-2xl mx-auto px-4 py-6 flex flex-col h-[calc(100vh-3.5rem)]">
      <div className="mb-4">
        <ProgressBar current={questionNum} total={totalQ} />
      </div>

      <div className="flex-1 bg-white border border-gray-200 rounded-2xl overflow-hidden flex flex-col shadow-sm">
        <div className="flex-1 overflow-y-auto space-y-4 p-4 pr-3">
          {messages.map((msg, i) => (
            <ChatBubble
              key={i}
              role={msg.role}
              text={msg.text}
              animate={i === messages.length - 1}
            />
          ))}
          {submitting && <TypingIndicator />}
          {done && !submitting && (
            <div className="text-center py-6 animate-fade-in">
              <p className="text-sm text-gray-500">
                Interview complete! Generating your summary...
              </p>
              <Loader2 className="w-5 h-5 animate-spin text-indigo-600 mx-auto mt-2" />
            </div>
          )}
          <div ref={scrollRef} />
        </div>

        {!done && (
          <form onSubmit={handleSubmit} className="flex gap-3 p-3 border-t border-gray-200 bg-white">
            <textarea
              ref={inputRef}
              value={input}
              onChange={(e) => {
                setInput(e.target.value)
                e.target.style.height = '44px'
                e.target.style.height = `${Math.min(e.target.scrollHeight, 160)}px`
              }}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault()
                  e.currentTarget.form?.requestSubmit()
                }
              }}
              placeholder="Type your answer..."
              disabled={submitting}
              rows={1}
              className="flex-1 px-4 py-3 rounded-xl border border-gray-300 focus:border-indigo-400
                         focus:ring-2 focus:ring-indigo-100 outline-none text-sm transition-all resize-none
                         max-h-40 overflow-y-auto break-all
                         disabled:opacity-50"
              style={{ height: '44px' }}
              autoFocus
            />
            <button
              type="submit"
              disabled={!input.trim() || submitting}
              className="px-4 py-3 bg-indigo-600 text-white rounded-xl font-medium text-sm
                         hover:bg-indigo-700 disabled:opacity-40 disabled:cursor-not-allowed
                         transition-colors self-end"
            >
              <Send className="w-4 h-4" />
            </button>
          </form>
        )}
      </div>
    </div>
  )
}
