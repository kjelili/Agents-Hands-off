from sqlalchemy import Column, String, DateTime, ForeignKey, Enum, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum
from app.db.session import Base


class SessionStatus(str, enum.Enum):
    RUNNING = "running"
    WATCH = "watch"
    FROZEN = "frozen"
    HANDED_OFF = "handed_off"
    HUMAN_CONTROLLING = "human_controlling"
    ENDED = "ended"


class Session(Base):
    __tablename__ = "sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    external_session_id = Column(String(255), nullable=False, index=True)
    channel = Column(String(50), nullable=False)  # webchat, email, voice
    status = Column(Enum(SessionStatus), default=SessionStatus.RUNNING, nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    ended_at = Column(DateTime, nullable=True)
    last_event_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    tenant = relationship("Tenant", backref="sessions")
    events = relationship("Event", back_populates="session", cascade="all, delete-orphan")
    scores = relationship("Score", back_populates="session", cascade="all, delete-orphan")
    handoffs = relationship("Handoff", back_populates="session", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_tenant_channel_last_event", "tenant_id", "channel", "last_event_at"),
    )
