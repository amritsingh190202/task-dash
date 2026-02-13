"""
SQLAlchemy models for Device & Network Monitoring.
"""
from sqlalchemy import Column, String, Float, Integer, DateTime, Boolean, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
from typing import Optional, List
import uuid
import enum

from app.db.database import Base


class DeviceType(str, enum.Enum):
    """Device type enumeration."""
    SERVER = "server"
    WORKSTATION = "workstation"
    ROUTER = "router"
    IOT = "iot"
    MOBILE = "mobile"
    OTHER = "other"


class DeviceStatus(str, enum.Enum):
    """Device status enumeration."""
    ONLINE = "online"
    OFFLINE = "offline"
    DEGRADED = "degraded"
    UNKNOWN = "unknown"


class Device(Base):
    """Device model for network monitoring."""
    __tablename__ = "devices"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    hostname: Mapped[str] = mapped_column(String(255), nullable=False)
    ip_address: Mapped[str] = mapped_column(String(45), nullable=False)  # IPv6 support
    mac_address: Mapped[Optional[str]] = mapped_column(String(17), nullable=True)
    
    device_type: Mapped[DeviceType] = mapped_column(
        SQLEnum(DeviceType), default=DeviceType.OTHER
    )
    status: Mapped[DeviceStatus] = mapped_column(
        SQLEnum(DeviceStatus), default=DeviceStatus.UNKNOWN
    )
    
    # Monitoring metrics
    last_ping_ms: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    avg_ping_ms: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    ping_std_dev: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    uptime_percentage: Mapped[float] = mapped_column(Float, default=0.0)
    
    # Anomaly detection
    is_anomaly: Mapped[bool] = mapped_column(Boolean, default=False)
    anomaly_score: Mapped[float] = mapped_column(Float, default=0.0)
    last_anomaly_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Timestamps
    last_seen_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    
    # Metadata
    metadata: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    # Relationships
    ping_logs: Mapped[List["PingLog"]] = relationship(
        "PingLog", back_populates="device", cascade="all, delete-orphan"
    )


class PingLog(Base):
    """Ping response time log for anomaly detection."""
    __tablename__ = "ping_logs"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    device_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("devices.id", ondelete="CASCADE")
    )
    
    response_time_ms: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    is_success: Mapped[bool] = mapped_column(Boolean, default=True)
    is_anomaly: Mapped[bool] = mapped_column(Boolean, default=False)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    device: Mapped["Device"] = relationship("Device", back_populates="ping_logs")


# Import for ForeignKey reference
from sqlalchemy import ForeignKey
