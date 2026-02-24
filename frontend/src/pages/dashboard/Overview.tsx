import { useQuery } from '@tanstack/react-query'
import { 
  MessageSquare, 
  Handshake, 
  AlertTriangle, 
  CheckCircle2,
  TrendingUp,
  TrendingDown
} from 'lucide-react'
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import clsx from 'clsx'
import { api } from '@/api/client'

export default function Overview() {
  const { data: metrics, isLoading } = useQuery({
    queryKey: ['analytics', 'overview'],
    queryFn: () => api.getOverview(),
  })
  
  const { data: reasons } = useQuery({
    queryKey: ['analytics', 'reasons'],
    queryFn: () => api.getHandoffReasons(),
  })
  
  // Mock data for charts (replace with real data)
  const handoffRateData = [
    { date: 'Mon', rate: 12 },
    { date: 'Tue', rate: 15 },
    { date: 'Wed', rate: 10 },
    { date: 'Thu', rate: 18 },
    { date: 'Fri', rate: 14 },
    { date: 'Sat', rate: 8 },
    { date: 'Sun', rate: 6 },
  ]
  
  const reasonsData = reasons ? Object.entries(reasons).map(([reason, count]) => ({
    reason: reason.length > 20 ? reason.substring(0, 20) + '...' : reason,
    count,
  })) : []
  
  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Overview</h1>
        <p className="text-gray-600">Monitor your AI agent health and handoff metrics</p>
      </div>
      
      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <KPICard
          icon={<MessageSquare className="w-6 h-6" />}
          label="Conversations Monitored"
          value={metrics?.conversations_monitored || 0}
          trend={+5.2}
        />
        <KPICard
          icon={<Handshake className="w-6 h-6" />}
          label="Handoff Rate"
          value={`${metrics?.handoff_rate || 0}%`}
          trend={-2.1}
        />
        <KPICard
          icon={<AlertTriangle className="w-6 h-6" />}
          label="Freeze Rate"
          value={`${metrics?.freeze_rate || 0}%`}
          trend={-1.5}
        />
        <KPICard
          icon={<CheckCircle2 className="w-6 h-6" />}
          label="Containment Rate"
          value={`${metrics?.containment_rate || 0}%`}
          trend={+3.2}
        />
      </div>
      
      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Handoff Rate Over Time</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={handoffRateData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="rate" stroke="#0ea5e9" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Top Handoff Reasons</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={reasonsData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="reason" angle={-45} textAnchor="end" height={100} />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#0ea5e9" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
      
      {/* What to Fix */}
      <div className="card">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">What to Fix</h3>
        <div className="space-y-4">
          <FixItem
            rank={1}
            issue="Tool: Billing API timeouts"
            impact="18% of handoffs"
            trend="+2.3pp"
          />
          <FixItem
            rank={2}
            issue="Intent: Cancel subscription"
            impact="12% of handoffs"
            trend="+1.1pp"
          />
          <FixItem
            rank={3}
            issue="Agent version 1.6.3 regression"
            impact="+4.2pp handoff rate"
            trend="New"
          />
        </div>
      </div>
    </div>
  )
}

function KPICard({ icon, label, value, trend }: { 
  icon: React.ReactNode
  label: string
  value: string | number
  trend: number
}) {
  const isPositive = trend > 0
  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <div className="text-gray-400">{icon}</div>
        {trend !== 0 && (
          <div className={clsx('flex items-center space-x-1 text-sm font-medium', isPositive ? 'text-red-600' : 'text-green-600')}>
            {isPositive ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
            <span>{Math.abs(trend)}%</span>
          </div>
        )}
      </div>
      <div className="text-3xl font-bold text-gray-900 mb-1">{value}</div>
      <div className="text-sm text-gray-600">{label}</div>
    </div>
  )
}

function FixItem({ rank, issue, impact, trend }: {
  rank: number
  issue: string
  impact: string
  trend: string
}) {
  return (
    <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
      <div className="flex items-center space-x-4">
        <div className="w-8 h-8 rounded-full bg-primary-100 text-primary-700 flex items-center justify-center font-semibold">
          {rank}
        </div>
        <div>
          <div className="font-medium text-gray-900">{issue}</div>
          <div className="text-sm text-gray-600">{impact}</div>
        </div>
      </div>
      <div className="text-sm font-medium text-gray-500">{trend}</div>
    </div>
  )
}

