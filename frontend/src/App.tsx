import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import LandingPage from './pages/LandingPage'
import DashboardLayout from './layouts/DashboardLayout'
import Overview from './pages/dashboard/Overview'
import LiveMonitor from './pages/dashboard/LiveMonitor'
import Handoffs from './pages/dashboard/Handoffs'
import SessionReplay from './pages/dashboard/SessionReplay'
import Rules from './pages/dashboard/Rules'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/dashboard" element={<DashboardLayout />}>
          <Route index element={<Navigate to="overview" replace />} />
          <Route path="overview" element={<Overview />} />
          <Route path="live" element={<LiveMonitor />} />
          <Route path="handoffs" element={<Handoffs />} />
          <Route path="sessions/:sessionId" element={<SessionReplay />} />
          <Route path="rules" element={<Rules />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
