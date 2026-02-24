const API_BASE = import.meta.env.VITE_API_URL || '/api/v1'

export interface SessionSummary {
  id: string
  external_session_id: string
  channel: string
  status: string
  started_at: string
  last_event_at: string
  latest_frustration_score?: number
}

export interface HandoffSummary {
  id: string
  session_id: string
  triggered_at: string
  trigger_reasons: string[]
  score_at_trigger: number
  integration_target?: string
}

export interface OverviewMetrics {
  conversations_monitored: number
  handoff_rate: number
  freeze_rate: number
  median_time_to_handoff?: number
  median_time_to_resolution?: number
  containment_rate: number
}

export interface Rule {
  id: string
  name: string
  enabled: boolean
  config: Record<string, any>
}

class APIClient {
  private async request<T>(endpoint: string, options?: RequestInit): Promise<T> {
    const response = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    })
    
    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`)
    }
    
    return response.json()
  }
  
  async getSessions(params?: { status?: string; channel?: string }): Promise<SessionSummary[]> {
    const query = new URLSearchParams()
    if (params?.status) query.append('status', params.status)
    if (params?.channel) query.append('channel', params.channel)
    
    return this.request<SessionSummary[]>(`/sessions?${query.toString()}`)
  }
  
  async getSession(sessionId: string): Promise<SessionSummary> {
    return this.request<SessionSummary>(`/sessions/${sessionId}`)
  }
  
  async getHandoffs(): Promise<HandoffSummary[]> {
    return this.request<HandoffSummary[]>('/handoffs')
  }
  
  async getHandoffCard(cardId: string) {
    return this.request(`/handoff-cards/${cardId}`)
  }
  
  async getOverview(): Promise<OverviewMetrics> {
    return this.request<OverviewMetrics>('/analytics/overview')
  }
  
  async getHandoffReasons(): Promise<Record<string, number>> {
    return this.request<Record<string, number>>('/analytics/reasons')
  }
  
  async getRules(): Promise<Rule[]> {
    return this.request<Rule[]>('/rules')
  }
}

export const api = new APIClient()
