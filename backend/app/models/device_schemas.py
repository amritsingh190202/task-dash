"""
Pydantic schemas for Device & Network Monitoring.
"""
from pydantic import BaseModel, Field, ConfigDict, IPvAnyAddress
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum


class DeviceType(str, Enum):
    """Device type options."""
    SERVER = "server"
    WORKSTATION = "workstation"
    ROUTER = "router"
    IOT = "iot"
    MOBILE = "mobile"
    OTHER = "other"


class DeviceStatus(str, Enum):
    """Device status options."""
    ONLINE = "online"
    OFFLINE = "offline"
    DEGRADED = "degraded"
    UNKNOWN = "unknown"


# ============== Device Schemas ==============

class DeviceBase(BaseModel):
    """Base device schema."""
    name: str = Field(..., min_length=1, max_length=100)
    hostname: str = Field(..., min_length=1, max_length=255)
    ip_address: str = Field(..., min_length=7, max_length=45)
    mac_address: Optional[str] = Field(None, pattern=r"^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$")
    device_type: DeviceType = Field(default=DeviceType.OTHER)
    metadata: Optional[Dict[str, Any]] = None


class DeviceCreate(DeviceBase):
    """Schema for creating a device."""
    pass


class DeviceUpdate(BaseModel):
    """Schema for updating a device."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    hostname: Optional[str] = Field(None, min_length=1, max_length=255)
    ip_address: Optional[str] = Field(None, min_length=7, max_length=45)
    mac_address: Optional[str] = Field(None, pattern=r"^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$")
    device_type: Optional[DeviceType] = None
    metadata: Optional[Dict[str, Any]] = None


class DeviceResponse(DeviceBase):
    """Full device response with metrics."""
    id: UUID
    status: DeviceStatus
    
    # Metrics
    last_ping_ms: Optional[float]
    avg_ping_ms: Optional[float]
    ping_std_dev: Optional[float]
    uptime_percentage: float
    
    # Anomaly info
    is_anomaly: bool
    anomaly_score: float
    last_anomaly_at: Optional[datetime]
    
    # Timestamps
    last_seen_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ============== Ping Log Schemas ==============

class PingLogResponse(BaseModel):
    """Ping log entry response."""
    id: UUID
    device_id: UUID
    response_time_ms: Optional[float]
    is_success: bool
    is_anomaly: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ============== Anomaly Detection Schemas ==============

class AnomalyAlert(BaseModel):
    """Anomaly detection alert."""
    device_id: UUID
    device_name: str
    alert_type: str  # "high_latency", "packet_loss", "offline"
    severity: str  # "warning", "critical"
    current_value: float
    expected_value: float
    std_deviation: float
    message: str
    detected_at: datetime


class NetworkHealthSummary(BaseModel):
    """Overall network health summary."""
    total_devices: int
    online_count: int
    offline_count: int
    degraded_count: int
    anomaly_count: int
    average_latency_ms: float
    health_score: float = Field(..., ge=0, le=100)
    active_alerts: List[AnomalyAlert] = Field(default_factory=list)


class DeviceMetricsTimeSeries(BaseModel):
    """Time series data for device metrics."""
    device_id: UUID
    timestamps: List[datetime]
    ping_values: List[Optional[float]]
    anomaly_markers: List[bool]
    trend_line: List[float]  # Smoothed trend
