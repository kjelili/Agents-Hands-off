from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Float, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.db.session import Base


class Handoff(Base):
    __tablename__ = "handoffs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey("sessions.id"), nullable=False, index=True)
    triggered_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    trigger_reasons_json = Column(JSON, nullable=False)
    score_at_trigger = Column(Float, nullable=False)
    card_id = Column(UUID(as_uuid=True), ForeignKey("handoff_cards.id"), nullable=True)
    integration_target = Column(String(255), nullable=True)  # Zendesk ticket ID, etc.

    session = relationship("Session", back_populates="handoffs")
    tenant = relationship("Tenant", backref="handoffs")
    card = relationship("HandoffCard", back_populates="handoff", uselist=False)

    __table_args__ = (
        Index("idx_tenant_triggered_at", "tenant_id", "triggered_at"),
    )


class HandoffCard(Base):
    __tablename__ = "handoff_cards"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey("sessions.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    user_goal = Column(String(500), nullable=True)
    summary = Column(String(2000), nullable=False)
    tried = Column(JSON, nullable=False)  # List of what AI tried
    failed = Column(JSON, nullable=False)  # List of what didn't work
    avoid_repeats = Column(JSON, nullable=False)  # What to avoid repeating
    suggested_opening = Column(String(500), nullable=False)
    tool_trace_json = Column(JSON, nullable=True)
    sparkline_json = Column(JSON, nullable=True)  # Frustration score timeline

    tenant = relationship("Tenant", backref="handoff_cards")
    session = relationship("Session", backref="handoff_cards")
    handoff = relationship("Handoff", back_populates="card", uselist=False)
