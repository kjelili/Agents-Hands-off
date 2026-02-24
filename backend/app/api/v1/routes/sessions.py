from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from app.db.session import get_db
from app.db.models.session import Session
from app.db.models.score import Score

router = APIRouter()


class SessionSummary(BaseModel):
    id: str
    external_session_id: str
    channel: str
    status: str
    started_at: datetime
    last_event_at: datetime
    latest_frustration_score: Optional[float] = None


class SessionDetail(SessionSummary):
    event_count: int
    score_count: int


@router.get("/sessions", response_model=List[SessionSummary])
async def list_sessions(
    from_date: Optional[datetime] = Query(None, alias="from"),
    to_date: Optional[datetime] = Query(None, alias="to"),
    status: Optional[str] = None,
    channel: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """List sessions with filters."""
    query = select(Session)
    
    if from_date:
        query = query.where(Session.started_at >= from_date)
    if to_date:
        query = query.where(Session.started_at <= to_date)
    if status:
        query = query.where(Session.status == status)
    if channel:
        query = query.where(Session.channel == channel)
    
    query = query.order_by(Session.started_at.desc()).limit(100)
    
    result = await db.execute(query)
    sessions = result.scalars().all()
    
    # Get latest scores
    summaries = []
    for session in sessions:
        # Get latest score
        score_result = await db.execute(
            select(Score)
            .where(Score.session_id == session.id)
            .order_by(Score.ts.desc())
            .limit(1)
        )
        latest_score = score_result.scalar_one_or_none()
        
        summaries.append(SessionSummary(
            id=str(session.id),
            external_session_id=session.external_session_id,
            channel=session.channel,
            status=session.status.value,
            started_at=session.started_at,
            last_event_at=session.last_event_at,
            latest_frustration_score=latest_score.frustration if latest_score else None,
        ))
    
    return summaries


@router.get("/sessions/{session_id}", response_model=SessionDetail)
async def get_session(
    session_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get session details."""
    result = await db.execute(select(Session).where(Session.id == session_id))
    session = result.scalar_one_or_none()
    
    if not session:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    
    # Get event count
    from app.db.models.event import Event
    event_count_result = await db.execute(
        select(func.count(Event.id)).where(Event.session_id == session_id)
    )
    event_count = event_count_result.scalar() or 0
    
    # Get score count
    score_count_result = await db.execute(
        select(func.count(Score.id)).where(Score.session_id == session_id)
    )
    score_count = score_count_result.scalar() or 0
    
    # Get latest score
    score_result = await db.execute(
        select(Score)
        .where(Score.session_id == session.id)
        .order_by(Score.ts.desc())
        .limit(1)
    )
    latest_score = score_result.scalar_one_or_none()
    
    return SessionDetail(
        id=str(session.id),
        external_session_id=session.external_session_id,
        channel=session.channel,
        status=session.status.value,
        started_at=session.started_at,
        last_event_at=session.last_event_at,
        latest_frustration_score=latest_score.frustration if latest_score else None,
        event_count=event_count,
        score_count=score_count,
    )
