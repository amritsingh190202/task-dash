"""
Pydantic schemas for Task Management API.
These define the request/response models with validation.
"""
from pydantic import BaseModel, Field, ConfigDict, field_validator
from datetime import datetime
from typing import Optional, List
from uuid import UUID
from enum import Enum


class TaskStatus(str, Enum):
    """Task status options."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class TaskPriority(str, Enum):
    """Task priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# ============== Tag Schemas ==============

class TagBase(BaseModel):
    """Base tag schema."""
    name: str = Field(..., min_length=1, max_length=50)
    color: str = Field(default="#6366f1", pattern=r"^#[0-9A-Fa-f]{6}$")


class TagCreate(TagBase):
    """Schema for creating a tag."""
    pass


class TagResponse(TagBase):
    """Schema for tag response."""
    id: UUID
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ============== Subtask Schemas ==============

class SubtaskBase(BaseModel):
    """Base subtask schema."""
    title: str = Field(..., min_length=1, max_length=255)


class SubtaskCreate(SubtaskBase):
    """Schema for creating a subtask."""
    order: int = Field(default=0, ge=0)


class SubtaskUpdate(BaseModel):
    """Schema for updating a subtask."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    is_completed: Optional[bool] = None
    order: Optional[int] = Field(None, ge=0)


class SubtaskResponse(SubtaskBase):
    """Schema for subtask response."""
    id: UUID
    task_id: UUID
    is_completed: bool
    order: int
    created_at: datetime
    completed_at: Optional[datetime]
    
    model_config = ConfigDict(from_attributes=True)


# ============== Smart Priority Schemas ==============

class PriorityBreakdown(BaseModel):
    """Breakdown of smart priority score components."""
    deadline_score: float = Field(..., ge=0, le=1, description="Score based on deadline proximity")
    keyword_score: float = Field(..., ge=0, le=1, description="Score based on urgency keywords")
    history_score: float = Field(..., ge=0, le=1, description="Score based on historical completion patterns")
    dependency_score: float = Field(..., ge=0, le=1, description="Score based on blocking dependencies")
    final_score: float = Field(..., ge=0, le=1, description="Weighted final score")
    explanation: str = Field(..., description="Human-readable explanation")


# ============== Task Schemas ==============

class TaskBase(BaseModel):
    """Base task schema with common fields."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=5000)
    manual_priority: TaskPriority = Field(default=TaskPriority.MEDIUM)
    due_date: Optional[datetime] = None
    estimated_minutes: Optional[int] = Field(None, ge=1, le=10080)  # Max 1 week


class TaskCreate(TaskBase):
    """Schema for creating a task."""
    tag_ids: Optional[List[UUID]] = Field(default_factory=list)
    dependency_ids: Optional[List[UUID]] = Field(default_factory=list)
    subtasks: Optional[List[SubtaskCreate]] = Field(default_factory=list)
    
    @field_validator('due_date')
    @classmethod
    def due_date_must_be_future(cls, v: Optional[datetime]) -> Optional[datetime]:
        if v and v < datetime.utcnow():
            # Allow past dates but warn (for flexibility)
            pass
        return v


class TaskUpdate(BaseModel):
    """Schema for updating a task."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=5000)
    status: Optional[TaskStatus] = None
    manual_priority: Optional[TaskPriority] = None
    due_date: Optional[datetime] = None
    estimated_minutes: Optional[int] = Field(None, ge=1, le=10080)
    actual_minutes: Optional[int] = Field(None, ge=1, le=10080)
    tag_ids: Optional[List[UUID]] = None
    dependency_ids: Optional[List[UUID]] = None


class TaskResponse(TaskBase):
    """Full task response with computed fields."""
    id: UUID
    status: TaskStatus
    
    # Smart priority (computed by ML)
    smart_priority_score: float = Field(..., ge=0, le=1)
    priority_breakdown: Optional[PriorityBreakdown] = None
    
    # Dates
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime]
    
    # Time tracking
    actual_minutes: Optional[int]
    
    # NLP extracted data
    extracted_keywords: Optional[List[str]] = None
    
    # Related entities
    tags: List[TagResponse] = Field(default_factory=list)
    subtasks: List[SubtaskResponse] = Field(default_factory=list)
    
    # Computed fields
    subtask_progress: float = Field(default=0.0, ge=0, le=1)
    is_overdue: bool = False
    
    model_config = ConfigDict(from_attributes=True)


class TaskListResponse(BaseModel):
    """Paginated task list response."""
    tasks: List[TaskResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# ============== Productivity Analytics Schemas ==============

class HeatmapDay(BaseModel):
    """Single day in productivity heatmap."""
    date: str  # YYYY-MM-DD format
    count: int
    level: int = Field(..., ge=0, le=4)  # 0=none, 4=max


class ProductivityHeatmap(BaseModel):
    """GitHub-style productivity heatmap data."""
    days: List[HeatmapDay]
    total_tasks: int
    streak_current: int
    streak_longest: int
    most_productive_day: Optional[str]  # Day of week


class ProductivityStats(BaseModel):
    """Overall productivity statistics."""
    tasks_completed_today: int
    tasks_completed_week: int
    tasks_completed_month: int
    average_completion_time: float  # minutes
    on_time_rate: float  # percentage of tasks completed before due date
    most_productive_hour: int  # 0-23
    most_productive_day: str  # Monday-Sunday


class WeatherProductivityCorrelation(BaseModel):
    """Weather impact on productivity."""
    weather_condition: str
    average_tasks_completed: float
    sample_size: int
    productivity_index: float = Field(..., ge=0, le=1)
