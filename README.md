# The Agent Handoff Protocol

> "The seamless airbag for when your AI agent crashes."

A Human-in-the-Loop Orchestration Layer for Agentic AI that provides real-time frustration detection, intelligent handoff management, and seamless human takeover.

## Architecture

- **Backend**: FastAPI (Python) with async support
- **Frontend**: React + TypeScript + Vite
- **Database**: PostgreSQL with pgvector (optional)
- **Cache/Stream**: Redis
- **Workers**: Celery for async tasks

## Project Structure

```
agent-handoff/
├── backend/          # FastAPI application
├── frontend/         # React application
├── infra/           # Docker & deployment configs
└── docs/            # Documentation
```

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- PostgreSQL 14+
- Redis 7+

### Development Setup

1. **Backend Setup**:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Frontend Setup**:
```bash
cd frontend
npm install
```

3. **Run with Docker Compose**:
```bash
docker-compose up -d
```

## Features

- 🧠 **Frustration Intelligence Engine**: Multi-signal composite scoring
- 🚦 **Agent State Freezer**: Transaction rollback for cognition
- 📋 **Handoff Card Generator**: Human-optimized cognitive briefs
- 🔄 **Real-time Monitoring**: WebSocket-based live dashboard
- 📊 **Analytics & Insights**: Comprehensive failure intelligence
- 🔐 **Enterprise Ready**: Multi-tenant, RBAC, audit logs

## Documentation

See `/docs` for detailed documentation on:
- API endpoints
- Frustration scoring formula
- Handoff card design
- Dashboard features
- Deployment guide
