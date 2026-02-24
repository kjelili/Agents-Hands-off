import { useQuery } from '@tanstack/react-query'
import { Activity, AlertCircle, CheckCircle, Clock } from 'lucide-react'
import { api } from '@/api/client'

export default function LiveMonitor() {
  const { data: sessions, isLoading } = useQuery({
    queryKey: ['sessions', 'live'],
    queryFn: () => api.getSessions({ status: 'running' }),
    refetchInterval: 5000, // Refresh every 5 seconds
  })
  
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Live Monitor</h1>
        <p className="text-gray-600">Real-time session monitoring and intervention</p>
      </div>
      
      <div className="card">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left py-3 px-4 font-semibold text-gray-900">Session ID</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-900">Channel</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-900">Frustration Score</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-900">State</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-900">Time in Session</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-900">Actions</th>
              </tr>
            </thead>
            <tbody>
              {isLoading ? (
                <tr>
                  <td colSpan={6} className="py-8 text-center text-gray-500">
                    Loading sessions...
                  </td>
                </tr>
              ) : sessions && sessions.length > 0 ? (
                sessions.map((session) => (
                  <tr key={session.id} className="border-b border-gray-100 hover:bg-gray-50">
                    <td className="py-3 px-4">
                      <code className="text-sm text-gray-600">{session.external_session_id.substring(0, 8)}...</code>
                    </td>
                    <td className="py-3 px-4">
                      <span className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-sm">
                        {session.channel}
                      </span>
                    </td>
                    <td className="py-3 px-4">
                      <FrustrationScore score={session.latest_frustration_score || 0} />
                    </td>
                    <td className="py-3 px-4">
                      <StateBadge state={session.status} />
                    </td>
                    <td className="py-3 px-4 text-sm text-gray-600">
                      <Clock className="w-4 h-4 inline mr-1" />
                      {formatDuration(session.started_at, session.last_event_at)}
                    </td>
                    <td className="py-3 px-4">
                      <button className="text-primary-600 hover:text-primary-700 text-sm font-medium">
                        View Card
                      </button>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={6} className="py-8 text-center text-gray-500">
                    No active sessions
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

function FrustrationScore({ score }: { score: number }) {
  const getColor = (score: number) => {
    if (score >= 80) return 'text-red-600 bg-red-50'
    if (score >= 70) return 'text-orange-600 bg-orange-50'
    if (score >= 50) return 'text-yellow-600 bg-yellow-50'
    return 'text-green-600 bg-green-50'
  }
  
  return (
    <div className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${getColor(score)}`}>
      <Activity className="w-3 h-3 mr-1" />
      {score.toFixed(1)}
    </div>
  )
}

function StateBadge({ state }: { state: string }) {
  const config: Record<string, { color: string; icon: React.ReactNode }> = {
    running: { color: 'bg-green-100 text-green-700', icon: <CheckCircle className="w-3 h-3" /> },
    watch: { color: 'bg-yellow-100 text-yellow-700', icon: <AlertCircle className="w-3 h-3" /> },
    frozen: { color: 'bg-red-100 text-red-700', icon: <AlertCircle className="w-3 h-3" /> },
    handed_off: { color: 'bg-blue-100 text-blue-700', icon: <CheckCircle className="w-3 h-3" /> },
  }
  
  const { color, icon } = config[state] || { color: 'bg-gray-100 text-gray-700', icon: null }
  
  return (
    <span className={`inline-flex items-center px-2 py-1 rounded text-sm font-medium ${color}`}>
      {icon && <span className="mr-1">{icon}</span>}
      {state}
    </span>
  )
}

function formatDuration(start: Date, end: Date): string {
  const diff = new Date(end).getTime() - new Date(start).getTime()
  const minutes = Math.floor(diff / 60000)
  const seconds = Math.floor((diff % 60000) / 1000)
  return `${minutes}m ${seconds}s`
}
