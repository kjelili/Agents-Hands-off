from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime
from app.db.session import get_db
from app.db.models.handoff import Handoff
from app.db.models.session import Session

router = APIRouter()


class OverviewMetrics(BaseModel):
    conversations_monitored: int
    handoff_rate: float
    freeze_rate: float
    median_time_to_handoff: Optional[float] = None
    median_time_to_resolution: Optional[float] = None
    containment_rate: float


@router.get("/analytics/overview", response_model=OverviewMetrics)
async def get_overview(
    from_date: Optional[datetime] = Query(None, alias="from"),
    to_date: Optional[datetime] = Query(None, alias="to"),
    db: AsyncSession = Depends(get_db),
):
    """Get overview analytics."""
    # Build base query
    session_query = select(Session)
    handoff_query = select(Handoff)
    
    if from_date:
        session_query = session_query.where(Session.started_at >= from_date)
        handoff_query = handoff_query.where(Handoff.triggered_at >= from_date)
    if to_date:
        session_query = session_query.where(Session.started_at <= to_date)
        handoff_query = handoff_query.where(Handoff.triggered_at <= to_date)
    
    # Count sessions
    session_count_result = await db.execute(select(func.count(Session.id)).select_from(session_query.subquery()))
    conversations_monitored = session_count_result.scalar() or 0
    
    # Count handoffs
    handoff_count_result = await db.execute(select(func.count(Handoff.id)).select_from(handoff_query.subquery()))
    handoff_count = handoff_count_result.scalar() or 0
    
    # Calculate rates
    handoff_rate = (handoff_count / conversations_monitored * 100) if conversations_monitored > 0 else 0.0
    
    # Count frozen sessions
    frozen_query = session_query.where(Session.status == "frozen")
    frozen_count_result = await db.execute(select(func.count(Session.id)).select_from(frozen_query.subquery()))
    freeze_count = frozen_count_result.scalar() or 0
    freeze_rate = (freeze_count / conversations_monitored * 100) if conversations_monitored > 0 else 0.0
    
    # Containment rate (sessions that didn't handoff)
    containment_rate = 100.0 - handoff_rate
    
    return OverviewMetrics(
        conversations_monitored=conversations_monitored,
        handoff_rate=round(handoff_rate, 2),
        freeze_rate=round(freeze_rate, 2),
        containment_rate=round(containment_rate, 2),
    )


@router.get("/analytics/reasons")
async def get_handoff_reasons(
    from_date: Optional[datetime] = Query(None, alias="from"),
    to_date: Optional[datetime] = Query(None, alias="to"),
    db: AsyncSession = Depends(get_db),
):
    """Get handoff reasons breakdown."""
    query = select(Handoff)
    
    if from_date:
        query = query.where(Handoff.triggered_at >= from_date)
    if to_date:
        query = query.where(Handoff.triggered_at <= to_date)
    
    result = await db.execute(query)
    handoffs = result.scalars().all()
    
    # Count reasons
    reason_counts: Dict[str, int] = {}
    for handoff in handoffs:
        reasons = handoff.trigger_reasons_json if isinstance(handoff.trigger_reasons_json, list) else []
        for reason in reasons:
            reason_counts[reason] = reason_counts.get(reason, 0) + 1
    
    return reason_counts
