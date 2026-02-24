import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { MessageSquare, Tool, AlertCircle, CheckCircle } from 'lucide-react'
import { api } from '@/api/client'

export default function SessionReplay() {
  const { sessionId } = useParams()
  const { data: session } = useQuery({
    queryKey: ['sessions', sessionId],
    queryFn: () => api.getSession(sessionId!),
  })
  
  // Mock handoff card data
  const handoffCard = {
    user_goal: "Resolve a billing overcharge from last month's invoice",
    summary: "User exchanged 8 messages with the AI assistant. AI attempted 3 tool operations. Handoff triggered due to: conversation loop detected.",
    tried: [
      { action: "Retrieved invoice data", success: true },
      { action: "Billing tool returned partial data", success: false },
      { action: "Repeated clarification request", success: false },
    ],
    failed: [
      { type: "tool_error", tool: "Billing API", error: "Partial data returned" },
      { type: "user_repetition", description: "User repeated similar question" },
    ],
    avoid_repeats: [
      "Repeating failed Billing API operation",
      "Asking user to repeat information",
    ],
    suggested_opening: "I can see you've been trying to resolve a billing overcharge and the system kept looping — I've got the full context and can fix this properly.",
  }
  
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Session Replay</h1>
        <p className="text-gray-600">Review session details and handoff card</p>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Timeline */}
        <div className="lg:col-span-2 card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Conversation Timeline</h2>
          <div className="space-y-4">
            <TimelineItem
              type="user"
              message="I was charged twice for my subscription last month"
              timestamp="10:23 AM"
            />
            <TimelineItem
              type="agent"
              message="I'll help you resolve that billing issue. Let me retrieve your invoice."
              timestamp="10:23 AM"
            />
            <TimelineItem
              type="tool"
              action="Retrieved invoice data"
              success={true}
              timestamp="10:23 AM"
            />
            <TimelineItem
              type="agent"
              message="I can see your invoice, but I need a bit more information. Can you confirm the exact amount?"
              timestamp="10:24 AM"
            />
            <TimelineItem
              type="user"
              message="I already told you - it's $99.99"
              timestamp="10:24 AM"
            />
            <TimelineItem
              type="tool"
              action="Billing tool returned partial data"
              success={false}
              timestamp="10:25 AM"
            />
            <TimelineItem
              type="agent"
              message="I apologize for the confusion. Let me try again..."
              timestamp="10:25 AM"
            />
          </div>
        </div>
        
        {/* Handoff Card */}
        <div className="card bg-primary-50 border-primary-200">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Handoff Card</h2>
          
          <div className="space-y-4">
            <div>
              <h3 className="text-sm font-semibold text-gray-700 mb-1">User Goal</h3>
              <p className="text-sm text-gray-900">{handoffCard.user_goal}</p>
            </div>
            
            <div>
              <h3 className="text-sm font-semibold text-gray-700 mb-1">Summary</h3>
              <p className="text-sm text-gray-900">{handoffCard.summary}</p>
            </div>
            
            <div>
              <h3 className="text-sm font-semibold text-gray-700 mb-2">What AI Tried</h3>
              <ul className="space-y-1">
                {handoffCard.tried.map((item, idx) => (
                  <li key={idx} className="flex items-start text-sm">
                    {item.success ? (
                      <CheckCircle className="w-4 h-4 text-green-600 mr-2 mt-0.5" />
                    ) : (
                      <AlertCircle className="w-4 h-4 text-red-600 mr-2 mt-0.5" />
                    )}
                    <span className="text-gray-900">{item.action}</span>
                  </li>
                ))}
              </ul>
            </div>
            
            <div>
              <h3 className="text-sm font-semibold text-gray-700 mb-2">Avoid Repeating</h3>
              <ul className="space-y-1">
                {handoffCard.avoid_repeats.map((item, idx) => (
                  <li key={idx} className="text-sm text-gray-900 flex items-start">
                    <span className="mr-2">•</span>
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </div>
            
            <div className="pt-4 border-t border-primary-200">
              <h3 className="text-sm font-semibold text-gray-700 mb-2">Suggested Opening</h3>
              <p className="text-sm text-gray-900 bg-white p-3 rounded border border-primary-200">
                {handoffCard.suggested_opening}
              </p>
              <button className="mt-2 text-xs text-primary-600 hover:text-primary-700">
                Copy to clipboard
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

function TimelineItem({ type, message, action, success, timestamp }: {
  type: 'user' | 'agent' | 'tool'
  message?: string
  action?: string
  success?: boolean
  timestamp: string
}) {
  const config = {
    user: { bg: 'bg-blue-50', border: 'border-blue-200', icon: <MessageSquare className="w-4 h-4 text-blue-600" /> },
    agent: { bg: 'bg-gray-50', border: 'border-gray-200', icon: <MessageSquare className="w-4 h-4 text-gray-600" /> },
    tool: { bg: 'bg-purple-50', border: 'border-purple-200', icon: <Tool className="w-4 h-4 text-purple-600" /> },
  }
  
  const { bg, border, icon } = config[type]
  
  return (
    <div className={`p-4 rounded-lg border ${bg} ${border}`}>
      <div className="flex items-start space-x-3">
        <div className="mt-0.5">{icon}</div>
        <div className="flex-1">
          {message && <p className="text-sm text-gray-900">{message}</p>}
          {action && (
            <div className="flex items-center space-x-2">
              {success !== undefined && (
                success ? (
                  <CheckCircle className="w-4 h-4 text-green-600" />
                ) : (
                  <AlertCircle className="w-4 h-4 text-red-600" />
                )
              )}
              <span className="text-sm text-gray-900">{action}</span>
            </div>
          )}
          <p className="text-xs text-gray-500 mt-1">{timestamp}</p>
        </div>
      </div>
    </div>
  )
}
