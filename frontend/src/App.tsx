import { Routes, Route, Navigate } from 'react-router-dom'
import { lazy, Suspense } from 'react'
import AppShell from './components/layout/AppShell'
import ProtectedRoute from './components/shared/ProtectedRoute'
import LoadingSpinner from './components/shared/LoadingSpinner'
import LoginPage from './pages/LoginPage'

const Dashboard = lazy(() => import('./pages/DashboardPage'))
const Investigation = lazy(() => import('./pages/InvestigationPage'))
const Story = lazy(() => import('./pages/StoryPage'))
const Analyst = lazy(() => import('./pages/AnalystPage'))
const Evidence = lazy(() => import('./pages/EvidencePage'))
const AskBI = lazy(() => import('./pages/AskBIPage'))
const Governance = lazy(() => import('./pages/GovernancePage'))
const Feedback = lazy(() => import('./pages/FeedbackPage'))
const Telemetry = lazy(() => import('./pages/TelemetryPage'))
const DataExplorer = lazy(() => import('./pages/DataExplorerPage'))
const Home = lazy(() => import('./pages/HomePage'))

function Fallback() {
  return <LoadingSpinner className="mt-32" />
}

export default function App() {
  return (
    <Suspense fallback={<Fallback />}>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route
          element={
            <ProtectedRoute>
              <AppShell />
            </ProtectedRoute>
          }
        >
          <Route path="/home" element={<Home />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/investigation/:id" element={<Investigation />} />
          <Route path="/story/:id" element={<Story />} />
          <Route path="/analyst/:id" element={<Analyst />} />
          <Route path="/evidence/:id" element={<Evidence />} />
          <Route path="/ask" element={<AskBI />} />
          <Route path="/governance" element={<Governance />} />
          <Route path="/feedback" element={<Feedback />} />
          <Route path="/telemetry" element={<Telemetry />} />
          <Route path="/data" element={<DataExplorer />} />
        </Route>
        <Route path="*" element={<Navigate to="/home" replace />} />
      </Routes>
    </Suspense>
  )
}
