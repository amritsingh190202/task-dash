"""
Device & Network Monitoring API Router
Real-time device status with anomaly detection.
"""
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from typing import List, Optional
from uuid import UUID
from datetime import datetime, timedelta
import asyncio
import subprocess
import platform

from app.db.database import get_db
from app.db.redis_cache import get_cache, RedisCache
from app.models.device_models import Device, PingLog
from app.models.device_models import DeviceType as DBDeviceType, DeviceStatus as DBDeviceStatus
from app.models.device_schemas import (
    DeviceCreate, DeviceUpdate, DeviceResponse,
    PingLogResponse, AnomalyAlert, NetworkHealthSummary,
    DeviceMetricsTimeSeries, DeviceType, DeviceStatus
)
from app.ml.anomaly_detector import anomaly_detector


router = APIRouter(prefix="/devices", tags=["Devices"])


# ============== Device CRUD ==============

@router.get("", response_model=List[DeviceResponse])
async def list_devices(
    status: Optional[DeviceStatus] = None,
    device_type: Optional[DeviceType] = None,
    db: AsyncSession = Depends(get_db)
):
    """List all monitored devices."""
    query = select(Device).order_by(Device.name)
    
    if status:
        query = query.where(Device.status == DBDeviceStatus(status.value))
    if device_type:
        query = query.where(Device.device_type == DBDeviceType(device_type.value))
    
    result = await db.execute(query)
    devices = result.scalars().all()
    
    return [DeviceResponse.model_validate(d) for d in devices]


@router.post("", response_model=DeviceResponse, status_code=201)
async def create_device(
    device_data: DeviceCreate,
    db: AsyncSession = Depends(get_db)
):
    """Add a new device to monitor."""
    device = Device(
        name=device_data.name,
        hostname=device_data.hostname,
        ip_address=device_data.ip_address,
        mac_address=device_data.mac_address,
        device_type=DBDeviceType(device_data.device_type.value),
        metadata=device_data.metadata
    )
    
    db.add(device)
    await db.commit()
    await db.refresh(device)
    
    return DeviceResponse.model_validate(device)


@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(
    device_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get device details."""
    result = await db.execute(select(Device).where(Device.id == device_id))
    device = result.scalar_one_or_none()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    return DeviceResponse.model_validate(device)


@router.patch("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: UUID,
    device_data: DeviceUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update device configuration."""
    result = await db.execute(select(Device).where(Device.id == device_id))
    device = result.scalar_one_or_none()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    for field, value in device_data.model_dump(exclude_unset=True).items():
        if field == "device_type" and value:
            setattr(device, field, DBDeviceType(value))
        elif value is not None:
            setattr(device, field, value)
    
    await db.commit()
    await db.refresh(device)
    
    return DeviceResponse.model_validate(device)


@router.delete("/{device_id}", status_code=204)
async def delete_device(
    device_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Remove a device from monitoring."""
    result = await db.execute(select(Device).where(Device.id == device_id))
    device = result.scalar_one_or_none()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    await db.delete(device)
    await db.commit()


# ============== Ping & Monitoring ==============

@router.post("/{device_id}/ping", response_model=PingLogResponse)
async def ping_device(
    device_id: UUID,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    cache: RedisCache = Depends(get_cache)
):
    """
    Ping a device and check for anomalies.
    Updates device status and triggers alerts if needed.
    """
    result = await db.execute(select(Device).where(Device.id == device_id))
    device = result.scalar_one_or_none()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    # Perform ping
    ping_result = await _perform_ping(device.ip_address)
    
    # Get historical data for anomaly detection
    hist_query = select(PingLog.response_time_ms).where(
        PingLog.device_id == device_id,
        PingLog.is_success == True
    ).order_by(desc(PingLog.created_at)).limit(100)
    
    hist_result = await db.execute(hist_query)
    historical_values = [r for r in hist_result.scalars().all() if r is not None]
    
    # Detect anomalies
    is_anomaly = False
    anomaly_result = None
    
    if ping_result["success"] and ping_result["response_time"]:
        anomaly_result = anomaly_detector.detect_ping_anomaly(
            ping_result["response_time"],
            historical_values
        )
        is_anomaly = anomaly_result.is_anomaly
    
    # Create ping log
    ping_log = PingLog(
        device_id=device_id,
        response_time_ms=ping_result["response_time"],
        is_success=ping_result["success"],
        is_anomaly=is_anomaly
    )
    
    db.add(ping_log)
    
    # Update device stats
    device.last_ping_ms = ping_result["response_time"]
    device.last_seen_at = datetime.utcnow() if ping_result["success"] else device.last_seen_at
    
    if ping_result["success"]:
        device.status = DBDeviceStatus.ONLINE
        
        # Update averages
        if historical_values:
            import numpy as np
            device.avg_ping_ms = float(np.mean(historical_values[-50:]))
            device.ping_std_dev = float(np.std(historical_values[-50:]))
    else:
        device.status = DBDeviceStatus.OFFLINE
    
    # Update anomaly status
    device.is_anomaly = is_anomaly
    if is_anomaly and anomaly_result:
        device.anomaly_score = anomaly_result.anomaly_score
        device.last_anomaly_at = datetime.utcnow()
        
        # Cache alert for real-time notifications
        alert = {
            "device_id": str(device_id),
            "device_name": device.name,
            "type": anomaly_result.alert_type,
            "severity": anomaly_result.severity,
            "message": anomaly_result.message,
            "timestamp": datetime.utcnow().isoformat()
        }
        await cache.lpush(f"alerts:{device_id}", alert)
        await cache.ltrim(f"alerts:{device_id}", 0, 99)  # Keep last 100
    
    await db.commit()
    await db.refresh(ping_log)
    
    return PingLogResponse.model_validate(ping_log)


@router.get("/{device_id}/metrics", response_model=DeviceMetricsTimeSeries)
async def get_device_metrics(
    device_id: UUID,
    hours: int = Query(24, ge=1, le=168),
    db: AsyncSession = Depends(get_db)
):
    """Get time-series metrics for a device."""
    result = await db.execute(select(Device).where(Device.id == device_id))
    device = result.scalar_one_or_none()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    since = datetime.utcnow() - timedelta(hours=hours)
    
    logs_query = select(PingLog).where(
        PingLog.device_id == device_id,
        PingLog.created_at >= since
    ).order_by(PingLog.created_at)
    
    logs_result = await db.execute(logs_query)
    logs = logs_result.scalars().all()
    
    timestamps = [log.created_at for log in logs]
    ping_values = [log.response_time_ms for log in logs]
    anomaly_markers = [log.is_anomaly for log in logs]
    
    # Calculate trend line (simple moving average)
    import numpy as np
    trend_line = []
    window = 5
    values_for_trend = [v if v is not None else 0 for v in ping_values]
    
    for i in range(len(values_for_trend)):
        start = max(0, i - window + 1)
        trend_line.append(float(np.mean(values_for_trend[start:i+1])))
    
    return DeviceMetricsTimeSeries(
        device_id=device_id,
        timestamps=timestamps,
        ping_values=ping_values,
        anomaly_markers=anomaly_markers,
        trend_line=trend_line
    )


# ============== Network Health ==============

@router.get("/health/summary", response_model=NetworkHealthSummary)
async def get_network_health(
    db: AsyncSession = Depends(get_db),
    cache: RedisCache = Depends(get_cache)
):
    """Get overall network health summary."""
    devices_result = await db.execute(select(Device))
    devices = devices_result.scalars().all()
    
    total = len(devices)
    online = sum(1 for d in devices if d.status == DBDeviceStatus.ONLINE)
    offline = sum(1 for d in devices if d.status == DBDeviceStatus.OFFLINE)
    degraded = sum(1 for d in devices if d.status == DBDeviceStatus.DEGRADED)
    anomalies = sum(1 for d in devices if d.is_anomaly)
    
    # Calculate average latency
    latencies = [d.last_ping_ms for d in devices if d.last_ping_ms is not None]
    avg_latency = sum(latencies) / len(latencies) if latencies else 0.0
    
    # Calculate health score
    if total == 0:
        health_score = 100.0
    else:
        health_score = (online / total * 80) + ((total - anomalies) / total * 20)
    
    # Get active alerts
    alerts = []
    for device in devices:
        if device.is_anomaly:
            alerts.append(AnomalyAlert(
                device_id=device.id,
                device_name=device.name,
                alert_type="anomaly",
                severity="warning",
                current_value=device.last_ping_ms or 0,
                expected_value=device.avg_ping_ms or 0,
                std_deviation=device.ping_std_dev or 0,
                message=f"Anomaly detected on {device.name}",
                detected_at=device.last_anomaly_at or datetime.utcnow()
            ))
    
    return NetworkHealthSummary(
        total_devices=total,
        online_count=online,
        offline_count=offline,
        degraded_count=degraded,
        anomaly_count=anomalies,
        average_latency_ms=round(avg_latency, 2),
        health_score=round(health_score, 1),
        active_alerts=alerts
    )


# ============== Helper Functions ==============

async def _perform_ping(ip_address: str, timeout: int = 3) -> dict:
    """
    Perform an actual ping to the IP address.
    Returns response time in milliseconds.
    """
    try:
        param = "-n" if platform.system().lower() == "windows" else "-c"
        timeout_param = "-w" if platform.system().lower() == "windows" else "-W"
        
        command = ["ping", param, "1", timeout_param, str(timeout * 1000 if platform.system().lower() == "windows" else timeout), ip_address]
        
        # Run ping in subprocess
        proc = await asyncio.create_subprocess_exec(
            *command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout + 2)
        
        if proc.returncode == 0:
            # Parse response time from output
            output = stdout.decode()
            import re
            
            # Windows: time=XXms or time<1ms
            # Linux: time=XX.X ms
            match = re.search(r"time[=<](\d+\.?\d*)\s*m?s", output, re.IGNORECASE)
            
            if match:
                response_time = float(match.group(1))
                return {"success": True, "response_time": response_time}
            
            return {"success": True, "response_time": 1.0}  # Default if parsing fails
        
        return {"success": False, "response_time": None}
        
    except asyncio.TimeoutError:
        return {"success": False, "response_time": None}
    except Exception as e:
        return {"success": False, "response_time": None, "error": str(e)}
