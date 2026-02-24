import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Handshake, AlertCircle, Clock } from 'lucide-react'
import { api } from '@/api/client'

export default function Handoffs() {
  const { data: handoffs, isLoading } = useQuery({
    queryKey: ['handoffs'],
    queryFn: () => api.getHandoffs(),
  })
  
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Handoffs</h1>
        <p className="text-gray-600">Review and analyze handoff events</p>
      </div>
      
      <div className="card">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left py-3 px-4 font-semibold text-gray-900">Timestamp</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-900">Session ID</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-900">Trigger Reasons</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-900">Score at Trigger</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-900">Actions</th>
              </tr>
            </thead>
            <tbody>
              {isLoading ? (
                <tr>
                  <td colSpan={5} className="py-8 text-center text-gray-500">
                    Loading handoffs...
                  </td>
                </tr>
              ) : handoffs && handoffs.length > 0 ? (
                handoffs.map((handoff) => (
                  <tr key={handoff.id} className="border-b border-gray-100 hover:bg-gray-50">
                    <td className="py-3 px-4 text-sm text-gray-600">
                      {new Date(handoff.triggered_at).toLocaleString()}
                    </td>
                    <td className="py-3 px-4">
                      <Link
                        to={`/dashboard/sessions/${handoff.session_id}`}
                        className="text-primary-600 hover:text-primary-700 text-sm font-mono"
                      >
                        {handoff.session_id.substring(0, 8)}...
                      </Link>
                    </td>
                    <td className="py-3 px-4">
                      <div className="flex flex-wrap gap-2">
                        {handoff.trigger_reasons.slice(0, 2).map((reason, idx) => (
                          <span
                            key={idx}
                            className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-xs"
                          >
                            {reason}
                          </span>
                        ))}
                        {handoff.trigger_reasons.length > 2 && (
                          <span className="text-xs text-gray-500">
                            +{handoff.trigger_reasons.length - 2} more
                          </span>
                        )}
                      </div>
                    </td>
                    <td className="py-3 px-4">
                      <span className="px-2 py-1 bg-red-100 text-red-700 rounded text-sm font-medium">
                        {handoff.score_at_trigger.toFixed(1)}
                      </span>
                    </td>
                    <td className="py-3 px-4">
                      <Link
                        to={`/dashboard/sessions/${handoff.session_id}`}
                        className="text-primary-600 hover:text-primary-700 text-sm font-medium"
                      >
                        View Card
                      </Link>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={5} className="py-8 text-center text-gray-500">
                    No handoffs found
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
