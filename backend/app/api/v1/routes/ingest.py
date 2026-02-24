from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime
import uuid
from app.db.session import get_db
from app.db.models.session import Session, SessionStatus
from app.db.models.event import Event, EventType, ActorType
from app.db.models.score import Score
from app.services.scoring import FrustrationScorer
from app.core.config import settings
from sqlalchemy import select

router = APIRouter()
scorer = FrustrationScorer()


class EventPayload(BaseModel):
    external_session_id: str
    event_type: Literal["user_message", "agent_message", "tool_call", "tool_result", "human_message", "outcome"]
    timestamp: Optional[datetime] = None
    actor: Literal["user", "agent", "tool", "human", "system"]
    payload: dict


class EventResponse(BaseModel):
    session_id: str
    frustration_score: float
    state: str
    handoff_id: Optional[str] = None
    handoff_card_id: Optional[str] = None


@router.post("/events", response_model=EventResponse)
async def ingest_event(
    event: EventPayload,
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    db: AsyncSession = Depends(get_db),
):
    """
    Ingest an event from the AI agent runtime.
    
    This is the main ingestion endpoint for real-time event streaming.
    """
    # TODO: Verify API key and get tenant_id
    # For MVP, use a default tenant
    tenant_id = uuid.uuid4()  # Placeholder - should come from API key
    
    # Get or create session
    result = await db.execute(
        select(Session).where(Session.external_session_id == event.external_session_id)
    )
    session = result.scalar_one_or_none()
    
    if not session:
        session = Session(
            id=uuid.uuid4(),
            tenant_id=tenant_id,
            external_session_id=event.external_session_id,
            channel="webchat",  # Default, should come from payload
            status=SessionStatus.RUNNING,
        )
        db.add(session)
        await db.commit()
        await db.refresh(session)
    
    # Create event
    event_timestamp = event.timestamp or datetime.utcnow()
    db_event = Event(
        id=uuid.uuid4(),
        tenant_id=tenant_id,
        session_id=session.id,
        ts=event_timestamp,
        type=EventType(event.event_type),
        actor=ActorType(event.actor),
        payload_json=event.payload,
    )
    db.add(db_event)
    
    # Update session last_event_at
    session.last_event_at = event_timestamp
    
    # Get recent events for scoring
    result = await db.execute(
        select(Event)
        .where(Event.session_id == session.id)
        .order_by(Event.ts.desc())
        .limit(50)
    )
    recent_events = result.scalars().all()
    
    # Convert to dict format for scorer
    events_data = [
        {
            "type": e.type.value,
            "actor": e.actor.value,
            "payload": e.payload_json,
            "timestamp": e.ts,
        }
        for e in reversed(recent_events)  # Oldest first
    ]
    
    # Calculate frustration score
    score_result = scorer.calculate_frustration_score(
        events_data,
        session.started_at,
    )
    
    # Store score
    score = Score(
        id=uuid.uuid4(),
        tenant_id=tenant_id,
        session_id=session.id,
        ts=event_timestamp,
        frustration=score_result["frustration"],
        velocity=score_result["velocity"],
        components_json=score_result["components"],
        reasons_json=score_result["reasons"],
    )
    db.add(score)
    
    # Check thresholds and update session status
    frustration = score_result["frustration"]
    if frustration >= settings.FRUSTRATION_THRESHOLD_HANDOFF:
        session.status = SessionStatus.FROZEN
        # TODO: Trigger handoff
    elif frustration >= settings.FRUSTRATION_THRESHOLD_WARNING:
        session.status = SessionStatus.WATCH
    elif frustration >= settings.FRUSTRATION_THRESHOLD_WATCH:
        session.status = SessionStatus.WATCH
    
    await db.commit()
    
    return EventResponse(
        session_id=str(session.id),
        frustration_score=frustration,
        state=session.status.value,
    )
