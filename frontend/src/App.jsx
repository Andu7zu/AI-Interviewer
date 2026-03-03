import { Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import TopicSelectPage from './pages/TopicSelectPage'
import InterviewPage from './pages/InterviewPage'
import SummaryPage from './pages/SummaryPage'
import HistoryPage from './pages/HistoryPage'

export default function App() {
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<TopicSelectPage />} />
          <Route path="/interview/:interviewId" element={<InterviewPage />} />
          <Route path="/summary/:interviewId" element={<SummaryPage />} />
          <Route path="/history" element={<HistoryPage />} />
        </Routes>
      </main>
    </div>
  )
}
