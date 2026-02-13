"""
Pydantic schemas for Weather and Notifications.
"""
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List
from uuid import UUID
from enum import Enum


# ============== Weather Schemas ==============

class WeatherCondition(str, Enum):
    """Weather condition types."""
    CLEAR = "clear"
    CLOUDY = "cloudy"
    PARTLY_CLOUDY = "partly_cloudy"
    RAIN = "rain"
    DRIZZLE = "drizzle"
    THUNDERSTORM = "thunderstorm"
    SNOW = "snow"
    FOG = "fog"
    WINDY = "windy"


class CurrentWeather(BaseModel):
    """Current weather data."""
    condition: WeatherCondition
    temperature: float  # Celsius
    feels_like: float
    humidity: int = Field(..., ge=0, le=100)
    wind_speed: float  # km/h
    wind_direction: str  # N, NE, E, etc.
    pressure: float  # hPa
    visibility: float  # km
    uv_index: int = Field(..., ge=0, le=11)
    description: str
    icon: str  # Icon code
    updated_at: datetime


class DailyForecast(BaseModel):
    """Daily weather forecast."""
    date: str  # YYYY-MM-DD
    day_name: str
    condition: WeatherCondition
    temp_high: float
    temp_low: float
    humidity: int
    precipitation_chance: int = Field(..., ge=0, le=100)
    description: str
    icon: str


class WeatherResponse(BaseModel):
    """Complete weather response."""
    location: str
    current: CurrentWeather
    forecast: List[DailyForecast] = Field(..., max_length=7)
    productivity_insight: Optional[str] = None  # AI-generated insight


class WeatherProductivityData(BaseModel):
    """Weather vs productivity correlation data."""
    condition: WeatherCondition
    average_tasks: float
    sample_days: int
    productivity_score: float = Field(..., ge=0, le=1)


class WeatherProductivityReport(BaseModel):
    """Full weather-productivity correlation report."""
    correlations: List[WeatherProductivityData]
    best_condition: WeatherCondition
    worst_condition: WeatherCondition
    insight: str
    data_period_days: int


# ============== Notification Schemas ==============

class NotificationSource(str, Enum):
    """Notification source types."""
    TASK = "task"
    CALENDAR = "calendar"
    GITHUB = "github"
    DEVICE = "device"
    WEATHER = "weather"
    SYSTEM = "system"


class NotificationPriority(str, Enum):
    """Notification priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class Notification(BaseModel):
    """Unified notification model."""
    id: UUID
    source: NotificationSource
    title: str
    message: str
    priority: NotificationPriority
    relevance_score: float = Field(..., ge=0, le=1)  # ML-computed relevance
    
    # Metadata
    source_id: Optional[str] = None  # ID in source system
    source_url: Optional[str] = None  # Link to source
    icon: Optional[str] = None
    
    # Status
    is_read: bool = False
    is_dismissed: bool = False
    
    # Timestamps
    created_at: datetime
    expires_at: Optional[datetime] = None


class NotificationFeed(BaseModel):
    """Aggregated notification feed."""
    notifications: List[Notification]
    unread_count: int
    high_priority_count: int


class NotificationSettings(BaseModel):
    """User notification preferences."""
    task_notifications: bool = True
    calendar_notifications: bool = True
    github_notifications: bool = True
    device_notifications: bool = True
    weather_alerts: bool = True
    quiet_hours_start: Optional[str] = None  # HH:MM format
    quiet_hours_end: Optional[str] = None


# ============== Widget Layout Schemas ==============

class WidgetType(str, Enum):
    """Available widget types."""
    TASKS = "tasks"
    WEATHER = "weather"
    DEVICES = "devices"
    CALENDAR = "calendar"
    GITHUB = "github"
    NOTIFICATIONS = "notifications"
    PRODUCTIVITY = "productivity"
    CLOCK = "clock"
    NOTES = "notes"


class WidgetPosition(BaseModel):
    """Widget position in grid."""
    x: int = Field(..., ge=0)
    y: int = Field(..., ge=0)
    w: int = Field(..., ge=1, le=12)  # Width in grid units
    h: int = Field(..., ge=1, le=12)  # Height in grid units


class WidgetConfig(BaseModel):
    """Widget configuration."""
    id: str
    type: WidgetType
    title: str
    position: WidgetPosition
    is_visible: bool = True
    settings: Optional[dict] = None


class DashboardLayout(BaseModel):
    """Complete dashboard layout configuration."""
    id: UUID
    name: str
    widgets: List[WidgetConfig]
    is_default: bool = False
    created_at: datetime
    updated_at: datetime
