import { Link } from 'react-router-dom'
import { ArrowRight, Shield, Zap, BarChart3, Users, CheckCircle2 } from 'lucide-react'

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-white to-primary-50">
      {/* Navigation */}
      <nav className="border-b border-gray-200 bg-white/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-2">
              <Shield className="w-8 h-8 text-primary-600" />
              <span className="text-xl font-bold text-gray-900">Agent Handoff Protocol</span>
            </div>
            <div className="flex items-center space-x-4">
              <Link to="/dashboard" className="text-gray-600 hover:text-gray-900 font-medium">
                Sign In
              </Link>
              <Link
                to="/dashboard"
                className="btn btn-primary flex items-center space-x-2"
              >
                <span>Get Started</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20 pb-32">
        <div className="text-center">
          <div className="inline-flex items-center px-4 py-2 rounded-full bg-primary-100 text-primary-700 text-sm font-medium mb-8">
            <span>🚦</span>
            <span className="ml-2">The seamless airbag for when your AI agent crashes</span>
          </div>
          
          <h1 className="text-5xl md:text-6xl lg:text-7xl font-bold text-gray-900 mb-6 leading-tight">
            Autonomous AI without a
            <span className="text-primary-600"> handoff protocol</span>
            <br />
            is reckless.
          </h1>
          
          <p className="text-xl text-gray-600 mb-12 max-w-3xl mx-auto leading-relaxed">
            The Agent Handoff Protocol is your AI's seatbelt, airbag, and incident report — all in one.
            Real-time frustration detection, intelligent handoffs, and seamless human takeover.
          </p>
          
          <div className="flex flex-col sm:flex-row items-center justify-center space-y-4 sm:space-y-0 sm:space-x-4">
            <Link
              to="/dashboard"
              className="btn btn-primary text-lg px-8 py-4 flex items-center space-x-2"
            >
              <span>Start Monitoring</span>
              <ArrowRight className="w-5 h-5" />
            </Link>
            <button className="btn btn-secondary text-lg px-8 py-4">
              Watch Demo
            </button>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-bold text-gray-900 mb-4">
            Why Agent Handoff Protocol?
          </h2>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Most companies optimize for AI autonomy and cost reduction.
            They neglect emotional degradation and cognitive continuity.
          </p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
          <FeatureCard
            icon={<Zap className="w-8 h-8" />}
            title="Frustration Intelligence"
            description="Multi-signal composite scoring that detects subtle failures before they escalate."
          />
          <FeatureCard
            icon={<Shield className="w-8 h-8" />}
            title="Agent State Freezer"
            description="Transaction rollback for cognition. Halts AI actions and preserves context instantly."
          />
          <FeatureCard
            icon={<BarChart3 className="w-8 h-8" />}
            title="Handoff Card Generator"
            description="Human-optimized cognitive briefs. Agents can act in <10 seconds without asking questions."
          />
          <FeatureCard
            icon={<Users className="w-8 h-8" />}
            title="Predictive Handoff"
            description="Trigger pre-emptive handoffs before anger, not after damage is done."
          />
          <FeatureCard
            icon={<BarChart3 className="w-8 h-8" />}
            title="Failure Intelligence"
            description="Every handoff feeds learning. Turn AI failure into training data and improvements."
          />
          <FeatureCard
            icon={<Shield className="w-8 h-8" />}
            title="Enterprise Ready"
            description="Compliance, audit logs, and explainability for regulated industries."
          />
        </div>
      </section>

      {/* Stats Section */}
      <section className="bg-gray-900 text-white py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-4 gap-8 text-center">
            <StatItem value="<10s" label="Time to human action" />
            <StatItem value="80+" label="Frustration threshold" />
            <StatItem value="100%" label="Context preservation" />
            <StatItem value="0" label="'How can I help?' questions" />
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="bg-gradient-to-r from-primary-600 to-primary-700 rounded-2xl p-12 text-center text-white">
          <h2 className="text-4xl font-bold mb-4">
            Ready to protect your AI agents?
          </h2>
          <p className="text-xl text-primary-100 mb-8 max-w-2xl mx-auto">
            Join companies that prioritize both AI autonomy and human continuity.
          </p>
          <Link
            to="/dashboard"
            className="inline-flex items-center space-x-2 bg-white text-primary-600 px-8 py-4 rounded-lg font-semibold hover:bg-gray-100 transition-colors"
          >
            <span>Get Started Free</span>
            <ArrowRight className="w-5 h-5" />
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-gray-200 bg-white py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row justify-between items-center">
            <div className="flex items-center space-x-2 mb-4 md:mb-0">
              <Shield className="w-6 h-6 text-primary-600" />
              <span className="text-lg font-semibold text-gray-900">Agent Handoff Protocol</span>
            </div>
            <p className="text-gray-600 text-sm">
              © 2024 Agent Handoff Protocol. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </div>
  )
}

function FeatureCard({ icon, title, description }: { icon: React.ReactNode; title: string; description: string }) {
  return (
    <div className="card hover:shadow-lg transition-shadow duration-200">
      <div className="text-primary-600 mb-4">{icon}</div>
      <h3 className="text-xl font-semibold text-gray-900 mb-2">{title}</h3>
      <p className="text-gray-600 leading-relaxed">{description}</p>
    </div>
  )
}

function StatItem({ value, label }: { value: string; label: string }) {
  return (
    <div>
      <div className="text-5xl font-bold mb-2">{value}</div>
      <div className="text-gray-400">{label}</div>
    </div>
  )
}
