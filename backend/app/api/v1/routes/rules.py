from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from uuid import UUID
from app.db.session import get_db
from app.db.models.rule import Rule

router = APIRouter()


class RuleResponse(BaseModel):
    id: str
    name: str
    enabled: bool
    config: dict


class RuleCreate(BaseModel):
    name: str
    enabled: bool = True
    config: dict


@router.get("/rules", response_model=List[RuleResponse])
async def list_rules(db: AsyncSession = Depends(get_db)):
    """List all rules."""
    result = await db.execute(select(Rule).where(Rule.enabled == True))
    rules = result.scalars().all()
    
    return [
        RuleResponse(
            id=str(rule.id),
            name=rule.name,
            enabled=rule.enabled,
            config=rule.config_json if isinstance(rule.config_json, dict) else {},
        )
        for rule in rules
    ]


@router.post("/rules", response_model=RuleResponse)
async def create_rule(rule: RuleCreate, db: AsyncSession = Depends(get_db)):
    """Create a new rule."""
    import uuid
    from datetime import datetime
    
    db_rule = Rule(
        id=uuid.uuid4(),
        tenant_id=uuid.uuid4(),  # TODO: Get from auth
        name=rule.name,
        enabled=rule.enabled,
        config_json=rule.config,
    )
    db.add(db_rule)
    await db.commit()
    await db.refresh(db_rule)
    
    return RuleResponse(
        id=str(db_rule.id),
        name=db_rule.name,
        enabled=db_rule.enabled,
        config=db_rule.config_json if isinstance(db_rule.config_json, dict) else {},
    )


@router.patch("/rules/{rule_id}", response_model=RuleResponse)
async def update_rule(
    rule_id: UUID,
    rule_update: RuleCreate,
    db: AsyncSession = Depends(get_db),
):
    """Update a rule."""
    result = await db.execute(select(Rule).where(Rule.id == rule_id))
    rule = result.scalar_one_or_none()
    
    if not rule:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rule not found")
    
    rule.name = rule_update.name
    rule.enabled = rule_update.enabled
    rule.config_json = rule_update.config
    rule.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(rule)
    
    return RuleResponse(
        id=str(rule.id),
        name=rule.name,
        enabled=rule.enabled,
        config=rule.config_json if isinstance(rule.config_json, dict) else {},
    )
