# Quick Start Guide

## Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (optional, for services)
- PostgreSQL 14+ (or use Docker)
- Redis 7+ (or use Docker)

## Setup Steps

### 1. Clone and Navigate

```bash
cd "C:\Users\DeLL\Desktop\Ready to deploy\Agents Hands-off"
```

### 2. Start Database Services

```bash
# Using Docker Compose
docker-compose up -d postgres redis

# Or use local PostgreSQL and Redis
```

### 3. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file (copy from .env.example)
# Edit DATABASE_URL and other settings

# Run database migrations (when Alembic is set up)
# alembic upgrade head

# Start server
uvicorn app.main:app --reload
```

Backend will run on: http://localhost:8000

### 4. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create .env file (copy from .env.example)
# Set VITE_API_URL=http://localhost:8000/api/v1

# Start development server
npm run dev
```

Frontend will run on: http://localhost:3000

## Access Points

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## Testing the Application

### 1. Landing Page

Navigate to http://localhost:3000 to see the landing page.

### 2. Dashboard

Navigate to http://localhost:3000/dashboard/overview to see the dashboard.

### 3. API Test

```bash
# Health check
curl http://localhost:8000/health

# Get sessions (requires auth in production)
curl http://localhost:8000/api/v1/sessions
```

## Docker Compose (Full Stack)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Troubleshooting

### Backend Issues

1. **Database Connection Error**
   - Check PostgreSQL is running
   - Verify DATABASE_URL in .env
   - Ensure database exists

2. **Import Errors**
   - Ensure virtual environment is activated
   - Reinstall dependencies: `pip install -r requirements.txt`

### Frontend Issues

1. **API Connection Error**
   - Check backend is running
   - Verify VITE_API_URL in .env
   - Check CORS settings in backend

2. **Build Errors**
   - Clear node_modules: `rm -rf node_modules && npm install`
   - Check Node.js version: `node --version` (should be 18+)

## Next Steps

1. Set up database migrations (Alembic)
2. Configure authentication
3. Add API keys for ingestion
4. Set up integration adapters (Zendesk/Salesforce)
5. Configure production environment variables

## Support

See BUILD_DOCUMENTATION.md for detailed build process and architecture.
