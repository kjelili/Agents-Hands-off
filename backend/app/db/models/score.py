from sqlalchemy import Column, Float, DateTime, ForeignKey, JSON, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.db.session import Base


class Score(Base):
    __tablename__ = "scores"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey("sessions.id"), nullable=False, index=True)
    ts = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    frustration = Column(Float, nullable=False)  # 0-100
    velocity = Column(Float, nullable=False)  # Rate of change
    components_json = Column(JSON, nullable=False)  # Breakdown of components
    reasons_json = Column(JSON, nullable=False)  # Trigger reasons

    session = relationship("Session", back_populates="scores")
    tenant = relationship("Tenant", backref="scores")

    __table_args__ = (
        Index("idx_tenant_session_ts", "tenant_id", "session_id", "ts"),
    )
