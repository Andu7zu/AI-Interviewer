import {
  Briefcase, Clock, FlaskConical, Palette, GraduationCap, Home, HelpCircle,
} from 'lucide-react'

const ICON_MAP = {
  briefcase: Briefcase,
  clock: Clock,
  flask: FlaskConical,
  palette: Palette,
  'graduation-cap': GraduationCap,
  home: Home,
}

export default function TopicCard({ topic, onClick }) {
  const Icon = ICON_MAP[topic.icon] || HelpCircle
  return (
    <button
      onClick={onClick}
      className="group flex flex-col items-start gap-3 p-5 rounded-xl border border-gray-200
                 bg-white hover:border-indigo-300 hover:shadow-md transition-all text-left cursor-pointer"
    >
      <div className="w-10 h-10 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center
                      group-hover:bg-indigo-100 transition-colors">
        <Icon className="w-5 h-5" />
      </div>
      <div>
        <h3 className="font-semibold text-gray-900">{topic.title}</h3>
        <p className="text-sm text-gray-500 mt-1">{topic.description}</p>
      </div>
    </button>
  )
}
