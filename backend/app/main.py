from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.routes import ingest, sessions, handoffs, analytics, rules, auth
from app.realtime.ws import manager

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Human-in-the-Loop Orchestration Layer for Agentic AI",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix=settings.API_V1_PREFIX, tags=["auth"])
app.include_router(ingest.router, prefix=settings.API_V1_PREFIX, tags=["ingestion"])
app.include_router(sessions.router, prefix=settings.API_V1_PREFIX, tags=["sessions"])
app.include_router(handoffs.router, prefix=settings.API_V1_PREFIX, tags=["handoffs"])
app.include_router(analytics.router, prefix=settings.API_V1_PREFIX, tags=["analytics"])
app.include_router(rules.router, prefix=settings.API_V1_PREFIX, tags=["rules"])


@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.websocket("/ws/live")
async def websocket_live(websocket: WebSocket, tenant_id: str = "default"):
    """WebSocket endpoint for live monitoring."""
    await manager.connect(websocket, tenant_id)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle incoming messages if needed
            await websocket.send_json({"type": "pong"})
    except Exception:
        manager.disconnect(websocket, tenant_id)
