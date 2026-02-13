"""
Anomaly Detection for Network Monitoring
Uses statistical methods to detect unusual network patterns.
"""
import numpy as np
from typing import List, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass
from scipy import stats

from app.core.config import settings


@dataclass
class AnomalyResult:
    """Result of anomaly detection analysis."""
    is_anomaly: bool
    anomaly_score: float  # 0-1, higher = more anomalous
    z_score: float
    current_value: float
    expected_value: float
    std_deviation: float
    alert_type: Optional[str]
    severity: Optional[str]  # "warning" or "critical"
    message: str


class AnomalyDetector:
    """
    Statistical anomaly detection for network metrics.
    
    Uses Z-score based detection with configurable thresholds.
    Implements exponential moving average for baseline calculation.
    """
    
    def __init__(
        self,
        std_threshold: float = settings.ANOMALY_STD_THRESHOLD,
        window_size: int = settings.PING_SAMPLE_SIZE
    ):
        self.std_threshold = std_threshold
        self.window_size = window_size
        self.critical_threshold = std_threshold * 1.5
    
    def detect_ping_anomaly(
        self,
        current_value: float,
        historical_values: List[float]
    ) -> AnomalyResult:
        """
        Detect if current ping response time is anomalous.
        
        Args:
            current_value: Current ping response time in ms
            historical_values: List of recent ping times
            
        Returns:
            AnomalyResult with detection details
        """
        if len(historical_values) < 10:
            # Not enough data for reliable detection
            return AnomalyResult(
                is_anomaly=False,
                anomaly_score=0.0,
                z_score=0.0,
                current_value=current_value,
                expected_value=current_value,
                std_deviation=0.0,
                alert_type=None,
                severity=None,
                message="Insufficient data for anomaly detection"
            )
        
        # Use recent window for statistics
        recent_values = np.array(historical_values[-self.window_size:])
        
        # Calculate robust statistics (using trimmed mean for outlier resistance)
        mean = stats.trim_mean(recent_values, 0.1)  # Trim 10% from each end
        std = np.std(recent_values)
        
        # Prevent division by zero
        if std < 0.1:
            std = 0.1
        
        # Calculate Z-score
        z_score = (current_value - mean) / std
        
        # Determine anomaly status
        is_anomaly = abs(z_score) > self.std_threshold
        
        # Calculate anomaly score (normalized to 0-1)
        anomaly_score = min(1.0, abs(z_score) / (self.critical_threshold * 1.5))
        
        # Determine alert type and severity
        alert_type = None
        severity = None
        message = "Normal operation"
        
        if is_anomaly:
            if z_score > 0:
                alert_type = "high_latency"
                if z_score > self.critical_threshold:
                    severity = "critical"
                    message = f"Critical latency spike: {current_value:.1f}ms (expected ~{mean:.1f}ms)"
                else:
                    severity = "warning"
                    message = f"Elevated latency: {current_value:.1f}ms (expected ~{mean:.1f}ms)"
            else:
                # Unusually low latency (rare but possible indicator)
                alert_type = "latency_drop"
                severity = "warning"
                message = f"Unusual latency drop: {current_value:.1f}ms (expected ~{mean:.1f}ms)"
        
        return AnomalyResult(
            is_anomaly=is_anomaly,
            anomaly_score=round(anomaly_score, 3),
            z_score=round(z_score, 3),
            current_value=current_value,
            expected_value=round(mean, 2),
            std_deviation=round(std, 2),
            alert_type=alert_type,
            severity=severity,
            message=message
        )
    
    def detect_uptime_anomaly(
        self,
        success_rate: float,
        historical_success_rates: List[float]
    ) -> AnomalyResult:
        """
        Detect anomalies in device uptime/availability.
        
        Args:
            success_rate: Current success rate (0-1)
            historical_success_rates: Historical success rates
            
        Returns:
            AnomalyResult with detection details
        """
        if len(historical_success_rates) < 5:
            return AnomalyResult(
                is_anomaly=False,
                anomaly_score=0.0,
                z_score=0.0,
                current_value=success_rate,
                expected_value=success_rate,
                std_deviation=0.0,
                alert_type=None,
                severity=None,
                message="Insufficient data for uptime analysis"
            )
        
        recent_rates = np.array(historical_success_rates[-30:])  # Last 30 samples
        mean = np.mean(recent_rates)
        std = np.std(recent_rates)
        
        if std < 0.01:
            std = 0.01
        
        z_score = (success_rate - mean) / std
        
        # For uptime, we only care about drops (negative z-score)
        is_anomaly = z_score < -self.std_threshold
        anomaly_score = min(1.0, max(0, -z_score) / self.critical_threshold)
        
        alert_type = None
        severity = None
        message = "Normal uptime"
        
        if is_anomaly:
            alert_type = "availability_drop"
            if success_rate < 0.5:
                severity = "critical"
                message = f"Severe availability issues: {success_rate*100:.1f}% success rate"
            else:
                severity = "warning"
                message = f"Degraded availability: {success_rate*100:.1f}% success rate"
        
        return AnomalyResult(
            is_anomaly=is_anomaly,
            anomaly_score=round(anomaly_score, 3),
            z_score=round(z_score, 3),
            current_value=success_rate,
            expected_value=round(mean, 3),
            std_deviation=round(std, 3),
            alert_type=alert_type,
            severity=severity,
            message=message
        )
    
    def calculate_trend(
        self,
        values: List[float],
        window: int = 10
    ) -> Tuple[float, str]:
        """
        Calculate the trend direction and magnitude.
        
        Returns:
            Tuple of (slope, trend_description)
        """
        if len(values) < window:
            return 0.0, "stable"
        
        recent = values[-window:]
        x = np.arange(len(recent))
        
        # Linear regression for trend
        slope, _, r_value, _, _ = stats.linregress(x, recent)
        
        # Normalize slope relative to mean
        mean = np.mean(recent)
        if mean > 0:
            normalized_slope = slope / mean
        else:
            normalized_slope = 0
        
        # Determine trend description
        if abs(normalized_slope) < 0.01:
            trend = "stable"
        elif normalized_slope > 0.05:
            trend = "increasing_rapidly"
        elif normalized_slope > 0:
            trend = "increasing"
        elif normalized_slope < -0.05:
            trend = "decreasing_rapidly"
        else:
            trend = "decreasing"
        
        return round(normalized_slope, 4), trend
    
    def get_percentile_thresholds(
        self,
        values: List[float]
    ) -> dict:
        """
        Calculate percentile-based thresholds for alerting.
        
        Returns:
            Dictionary with p50, p75, p90, p95, p99 values
        """
        if len(values) < 10:
            return {}
        
        arr = np.array(values)
        return {
            "p50": round(np.percentile(arr, 50), 2),
            "p75": round(np.percentile(arr, 75), 2),
            "p90": round(np.percentile(arr, 90), 2),
            "p95": round(np.percentile(arr, 95), 2),
            "p99": round(np.percentile(arr, 99), 2),
        }


# Singleton instance
anomaly_detector = AnomalyDetector()
