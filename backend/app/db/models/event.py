from sqlalchemy import Column, String, DateTime, ForeignKey, Enum, JSON, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum
from app.db.session import Base


class EventType(str, enum.Enum):
    USER_MESSAGE = "user_message"
    AGENT_MESSAGE = "agent_message"
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"
    HANDOFF_TRIGGERED = "handoff_triggered"
    HUMAN_MESSAGE = "human_message"
    OUTCOME = "outcome"


class ActorType(str, enum.Enum):
    USER = "user"
    AGENT = "agent"
    TOOL = "tool"
    HUMAN = "human"
    SYSTEM = "system"


class Event(Base):
    __tablename__ = "events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey("sessions.id"), nullable=False, index=True)
    ts = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    type = Column(Enum(EventType), nullable=False)
    actor = Column(Enum(ActorType), nullable=False)
    payload_json = Column(JSON, nullable=False)

    session = relationship("Session", back_populates="events")
    tenant = relationship("Tenant", backref="events")

    __table_args__ = (
        Index("idx_tenant_session_ts", "tenant_id", "session_id", "ts"),
    )
