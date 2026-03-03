import { Bot, User } from 'lucide-react'

export default function ChatBubble({ role, text, animate = false }) {
  const isAI = role === 'ai'
  return (
    <div
      className={`flex gap-3 ${isAI ? '' : 'flex-row-reverse'} ${animate ? 'animate-fade-in' : ''}`}
    >
      <div
        className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
          isAI ? 'bg-indigo-100 text-indigo-600' : 'bg-emerald-100 text-emerald-600'
        }`}
      >
        {isAI ? <Bot className="w-4 h-4" /> : <User className="w-4 h-4" />}
      </div>
      <div
        className={`max-w-[75%] px-4 py-3 rounded-2xl text-sm leading-relaxed ${
          isAI
            ? 'bg-white border border-gray-200 text-gray-800 rounded-tl-sm'
            : 'bg-indigo-600 text-white rounded-tr-sm'
        }`}
      >
        {text}
      </div>
    </div>
  )
}
