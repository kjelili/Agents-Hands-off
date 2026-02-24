from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from app.db.session import get_db
from app.db.models.handoff import Handoff, HandoffCard

router = APIRouter()


class HandoffSummary(BaseModel):
    id: str
    session_id: str
    triggered_at: datetime
    trigger_reasons: List[str]
    score_at_trigger: float
    integration_target: Optional[str] = None


class HandoffCardResponse(BaseModel):
    id: str
    user_goal: Optional[str]
    summary: str
    tried: List[dict]
    failed: List[dict]
    avoid_repeats: List[str]
    suggested_opening: str
    tool_trace: Optional[List[dict]] = None
    sparkline: Optional[List[float]] = None


@router.get("/handoffs", response_model=List[HandoffSummary])
async def list_handoffs(
    from_date: Optional[datetime] = Query(None, alias="from"),
    to_date: Optional[datetime] = Query(None, alias="to"),
    reason: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """List handoffs with filters."""
    query = select(Handoff)
    
    if from_date:
        query = query.where(Handoff.triggered_at >= from_date)
    if to_date:
        query = query.where(Handoff.triggered_at <= to_date)
    
    query = query.order_by(Handoff.triggered_at.desc()).limit(100)
    
    result = await db.execute(query)
    handoffs = result.scalars().all()
    
    summaries = []
    for handoff in handoffs:
        reasons = handoff.trigger_reasons_json if isinstance(handoff.trigger_reasons_json, list) else []
        summaries.append(HandoffSummary(
            id=str(handoff.id),
            session_id=str(handoff.session_id),
            triggered_at=handoff.triggered_at,
            trigger_reasons=reasons,
            score_at_trigger=handoff.score_at_trigger,
            integration_target=handoff.integration_target,
        ))
    
    return summaries


@router.get("/handoff-cards/{card_id}", response_model=HandoffCardResponse)
async def get_handoff_card(
    card_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get a handoff card by ID."""
    result = await db.execute(select(HandoffCard).where(HandoffCard.id == card_id))
    card = result.scalar_one_or_none()
    
    if not card:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Handoff card not found")
    
    return HandoffCardResponse(
        id=str(card.id),
        user_goal=card.user_goal,
        summary=card.summary,
        tried=card.tried if isinstance(card.tried, list) else [],
        failed=card.failed if isinstance(card.failed, list) else [],
        avoid_repeats=card.avoid_repeats if isinstance(card.avoid_repeats, list) else [],
        suggested_opening=card.suggested_opening,
        tool_trace=card.tool_trace_json if isinstance(card.tool_trace_json, list) else None,
        sparkline=card.sparkline_json if isinstance(card.sparkline_json, list) else None,
    )
