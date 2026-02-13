"""
Task Management API Router
CRUD operations with smart priority scoring.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from sqlalchemy.orm import selectinload
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from app.db.database import get_db
from app.models.task_models import Task, Subtask, Tag, TaskCompletionLog
from app.models.task_models import TaskStatus as DBTaskStatus, TaskPriority as DBTaskPriority
from app.models.task_schemas import (
    TaskCreate, TaskUpdate, TaskResponse, TaskListResponse,
    TagCreate, TagResponse,
    SubtaskCreate, SubtaskUpdate, SubtaskResponse,
    TaskStatus, TaskPriority, PriorityBreakdown
)
from app.ml.priority_scorer import priority_scorer, TaskContext, extract_keywords


router = APIRouter(prefix="/tasks", tags=["Tasks"])


# ============== Task CRUD ==============

@router.get("", response_model=TaskListResponse)
async def list_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    tag_id: Optional[UUID] = None,
    sort_by: str = Query("smart_priority", regex="^(smart_priority|due_date|created_at|title)$"),
    sort_order: str = Query("desc", regex="^(asc|desc)$"),
    db: AsyncSession = Depends(get_db)
):
    """
    List tasks with filtering, sorting, and pagination.
    Default sort is by smart_priority_score (highest first).
    """
    # Build query
    query = select(Task).options(
        selectinload(Task.tags),
        selectinload(Task.subtasks)
    )
    
    # Apply filters
    if status:
        query = query.where(Task.status == DBTaskStatus(status.value))
    if priority:
        query = query.where(Task.manual_priority == DBTaskPriority(priority.value))
    if tag_id:
        query = query.join(Task.tags).where(Tag.id == tag_id)
    
    # Get total count
    count_query = select(func.count()).select_from(Task)
    if status:
        count_query = count_query.where(Task.status == DBTaskStatus(status.value))
    total = await db.scalar(count_query)
    
    # Apply sorting
    sort_column = getattr(Task, sort_by)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())
    
    # Apply pagination
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    
    result = await db.execute(query)
    tasks = result.scalars().all()
    
    # Convert to response models
    task_responses = []
    for task in tasks:
        task_resp = _task_to_response(task)
        task_responses.append(task_resp)
    
    return TaskListResponse(
        tasks=task_responses,
        total=total or 0,
        page=page,
        page_size=page_size,
        total_pages=(total or 0 + page_size - 1) // page_size
    )


@router.post("", response_model=TaskResponse, status_code=201)
async def create_task(
    task_data: TaskCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new task with automatic priority scoring.
    """
    # Extract keywords from title/description
    text = f"{task_data.title} {task_data.description or ''}"
    keywords = extract_keywords(text)
    
    # Create task
    task = Task(
        title=task_data.title,
        description=task_data.description,
        manual_priority=DBTaskPriority(task_data.manual_priority.value),
        due_date=task_data.due_date,
        estimated_minutes=task_data.estimated_minutes,
        extracted_keywords=keywords,
    )
    
    # Add tags
    if task_data.tag_ids:
        tags_result = await db.execute(
            select(Tag).where(Tag.id.in_(task_data.tag_ids))
        )
        task.tags = list(tags_result.scalars().all())
    
    # Add subtasks
    for i, subtask_data in enumerate(task_data.subtasks or []):
        subtask = Subtask(
            title=subtask_data.title,
            order=subtask_data.order if subtask_data.order else i
        )
        task.subtasks.append(subtask)
    
    # Calculate smart priority
    context = TaskContext(
        title=task.title,
        description=task.description,
        manual_priority=task_data.manual_priority,
        due_date=task.due_date,
        created_at=datetime.utcnow(),
        estimated_minutes=task.estimated_minutes,
        dependency_count=len(task_data.dependency_ids or []),
        subtask_count=len(task.subtasks),
    )
    
    score, breakdown = priority_scorer.calculate_priority(context)
    task.smart_priority_score = score
    task.priority_breakdown = breakdown.model_dump()
    
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    # Reload with relationships
    result = await db.execute(
        select(Task)
        .options(selectinload(Task.tags), selectinload(Task.subtasks))
        .where(Task.id == task.id)
    )
    task = result.scalar_one()
    
    return _task_to_response(task)


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a single task by ID."""
    result = await db.execute(
        select(Task)
        .options(selectinload(Task.tags), selectinload(Task.subtasks))
        .where(Task.id == task_id)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return _task_to_response(task)


@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: UUID,
    task_data: TaskUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a task and recalculate priority."""
    result = await db.execute(
        select(Task)
        .options(selectinload(Task.tags), selectinload(Task.subtasks))
        .where(Task.id == task_id)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Update fields
    if task_data.title is not None:
        task.title = task_data.title
    if task_data.description is not None:
        task.description = task_data.description
    if task_data.status is not None:
        task.status = DBTaskStatus(task_data.status.value)
        if task_data.status == TaskStatus.COMPLETED:
            task.completed_at = datetime.utcnow()
    if task_data.manual_priority is not None:
        task.manual_priority = DBTaskPriority(task_data.manual_priority.value)
    if task_data.due_date is not None:
        task.due_date = task_data.due_date
    if task_data.estimated_minutes is not None:
        task.estimated_minutes = task_data.estimated_minutes
    if task_data.actual_minutes is not None:
        task.actual_minutes = task_data.actual_minutes
    
    # Update tags
    if task_data.tag_ids is not None:
        tags_result = await db.execute(
            select(Tag).where(Tag.id.in_(task_data.tag_ids))
        )
        task.tags = list(tags_result.scalars().all())
    
    # Re-extract keywords if text changed
    if task_data.title or task_data.description:
        text = f"{task.title} {task.description or ''}"
        task.extracted_keywords = extract_keywords(text)
    
    # Recalculate priority
    context = TaskContext(
        title=task.title,
        description=task.description,
        manual_priority=TaskPriority(task.manual_priority.value),
        due_date=task.due_date,
        created_at=task.created_at,
        estimated_minutes=task.estimated_minutes,
        subtask_count=len(task.subtasks),
        completed_subtask_count=sum(1 for s in task.subtasks if s.is_completed),
    )
    
    score, breakdown = priority_scorer.calculate_priority(context)
    task.smart_priority_score = score
    task.priority_breakdown = breakdown.model_dump()
    
    await db.commit()
    await db.refresh(task)
    
    return _task_to_response(task)


@router.delete("/{task_id}", status_code=204)
async def delete_task(
    task_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a task."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    await db.delete(task)
    await db.commit()


# ============== Subtask Operations ==============

@router.post("/{task_id}/subtasks", response_model=SubtaskResponse, status_code=201)
async def create_subtask(
    task_id: UUID,
    subtask_data: SubtaskCreate,
    db: AsyncSession = Depends(get_db)
):
    """Add a subtask to a task."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    subtask = Subtask(
        task_id=task_id,
        title=subtask_data.title,
        order=subtask_data.order
    )
    
    db.add(subtask)
    await db.commit()
    await db.refresh(subtask)
    
    return SubtaskResponse.model_validate(subtask)


@router.patch("/{task_id}/subtasks/{subtask_id}", response_model=SubtaskResponse)
async def update_subtask(
    task_id: UUID,
    subtask_id: UUID,
    subtask_data: SubtaskUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a subtask."""
    result = await db.execute(
        select(Subtask).where(
            and_(Subtask.id == subtask_id, Subtask.task_id == task_id)
        )
    )
    subtask = result.scalar_one_or_none()
    
    if not subtask:
        raise HTTPException(status_code=404, detail="Subtask not found")
    
    if subtask_data.title is not None:
        subtask.title = subtask_data.title
    if subtask_data.is_completed is not None:
        subtask.is_completed = subtask_data.is_completed
        if subtask_data.is_completed:
            subtask.completed_at = datetime.utcnow()
    if subtask_data.order is not None:
        subtask.order = subtask_data.order
    
    await db.commit()
    await db.refresh(subtask)
    
    return SubtaskResponse.model_validate(subtask)


@router.delete("/{task_id}/subtasks/{subtask_id}", status_code=204)
async def delete_subtask(
    task_id: UUID,
    subtask_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a subtask."""
    result = await db.execute(
        select(Subtask).where(
            and_(Subtask.id == subtask_id, Subtask.task_id == task_id)
        )
    )
    subtask = result.scalar_one_or_none()
    
    if not subtask:
        raise HTTPException(status_code=404, detail="Subtask not found")
    
    await db.delete(subtask)
    await db.commit()


# ============== Tags ==============

@router.get("/tags/all", response_model=List[TagResponse])
async def list_tags(db: AsyncSession = Depends(get_db)):
    """List all tags."""
    result = await db.execute(select(Tag).order_by(Tag.name))
    tags = result.scalars().all()
    return [TagResponse.model_validate(t) for t in tags]


@router.post("/tags", response_model=TagResponse, status_code=201)
async def create_tag(
    tag_data: TagCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new tag."""
    # Check if tag exists
    existing = await db.execute(
        select(Tag).where(Tag.name == tag_data.name)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Tag already exists")
    
    tag = Tag(name=tag_data.name, color=tag_data.color)
    db.add(tag)
    await db.commit()
    await db.refresh(tag)
    
    return TagResponse.model_validate(tag)


# ============== Helper Functions ==============

def _task_to_response(task: Task) -> TaskResponse:
    """Convert SQLAlchemy Task to Pydantic response."""
    subtask_count = len(task.subtasks)
    completed_subtasks = sum(1 for s in task.subtasks if s.is_completed)
    
    return TaskResponse(
        id=task.id,
        title=task.title,
        description=task.description,
        status=TaskStatus(task.status.value),
        manual_priority=TaskPriority(task.manual_priority.value),
        smart_priority_score=task.smart_priority_score,
        priority_breakdown=PriorityBreakdown(**task.priority_breakdown) if task.priority_breakdown else None,
        due_date=task.due_date,
        created_at=task.created_at,
        updated_at=task.updated_at,
        completed_at=task.completed_at,
        estimated_minutes=task.estimated_minutes,
        actual_minutes=task.actual_minutes,
        extracted_keywords=task.extracted_keywords,
        tags=[TagResponse.model_validate(t) for t in task.tags],
        subtasks=[SubtaskResponse.model_validate(s) for s in sorted(task.subtasks, key=lambda x: x.order)],
        subtask_progress=completed_subtasks / subtask_count if subtask_count > 0 else 0.0,
        is_overdue=task.due_date is not None and task.due_date < datetime.utcnow() and task.status != DBTaskStatus.COMPLETED
    )
