from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from app.db.session import Base


class Outcome(Base):
    __tablename__ = "outcomes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey("sessions.id"), nullable=False, index=True)
    resolution = Column(String(50), nullable=True)  # resolved, escalated, abandoned
    csat = Column(Integer, nullable=True)  # 1-5 or 1-10
    tags_json = Column(JSON, nullable=True)
    resolved_at = Column(DateTime, default=datetime.utcnow, nullable=False)
