"""
Dashboard Layout & Widget Configuration API Router
Handles widget arrangement and user preferences.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from uuid import UUID, uuid4
from datetime import datetime

from app.db.database import get_db
from app.db.redis_cache import get_cache, RedisCache
from app.models.widget_schemas import (
    WidgetConfig, WidgetPosition, WidgetType, DashboardLayout,
    Notification, NotificationFeed, NotificationSource, NotificationPriority
)
from app.ml.notification_ranker import notification_ranker, NotificationContext


router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


# ============== Default Layouts ==============

DEFAULT_WIDGETS = [
    WidgetConfig(
        id="tasks-main",
        type=WidgetType.TASKS,
        title="Tasks",
        position=WidgetPosition(x=0, y=0, w=6, h=4),
        is_visible=True,
        settings={"showCompleted": False, "sortBy": "priority"}
    ),
    WidgetConfig(
        id="weather-main",
        type=WidgetType.WEATHER,
        title="Weather",
        position=WidgetPosition(x=6, y=0, w=3, h=2),
        is_visible=True,
        settings={"showForecast": True}
    ),
    WidgetConfig(
        id="devices-main",
        type=WidgetType.DEVICES,
        title="Network Status",
        position=WidgetPosition(x=9, y=0, w=3, h=2),
        is_visible=True,
        settings={"showOfflineOnly": False}
    ),
    WidgetConfig(
        id="productivity-main",
        type=WidgetType.PRODUCTIVITY,
        title="Productivity",
        position=WidgetPosition(x=6, y=2, w=6, h=2),
        is_visible=True,
        settings={"period": "week"}
    ),
    WidgetConfig(
        id="notifications-main",
        type=WidgetType.NOTIFICATIONS,
        title="Notifications",
        position=WidgetPosition(x=0, y=4, w=4, h=3),
        is_visible=True,
        settings={"maxItems": 10}
    ),
    WidgetConfig(
        id="calendar-main",
        type=WidgetType.CALENDAR,
        title="Calendar",
        position=WidgetPosition(x=4, y=4, w=4, h=3),
        is_visible=True,
        settings={"view": "week"}
    ),
    WidgetConfig(
        id="clock-main",
        type=WidgetType.CLOCK,
        title="Clock",
        position=WidgetPosition(x=8, y=4, w=2, h=1),
        is_visible=True,
        settings={"showSeconds": False, "format": "24h"}
    ),
    WidgetConfig(
        id="notes-main",
        type=WidgetType.NOTES,
        title="Quick Notes",
        position=WidgetPosition(x=10, y=4, w=2, h=3),
        is_visible=True,
        settings={}
    ),
]


# ============== Layout Endpoints ==============

@router.get("/layout", response_model=DashboardLayout)
async def get_dashboard_layout(
    cache: RedisCache = Depends(get_cache)
):
    """
    Get the current dashboard layout.
    Returns default layout if no custom layout is saved.
    """
    # Try to get from cache (user-specific in production)
    cached_layout = await cache.get("dashboard:layout:default")
    
    if cached_layout:
        return DashboardLayout(**cached_layout)
    
    # Return default layout
    return DashboardLayout(
        id=uuid4(),
        name="Default Layout",
        widgets=DEFAULT_WIDGETS,
        is_default=True,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )


@router.put("/layout", response_model=DashboardLayout)
async def save_dashboard_layout(
    layout: DashboardLayout,
    cache: RedisCache = Depends(get_cache)
):
    """
    Save a custom dashboard layout.
    Used when user rearranges or customizes widgets.
    """
    layout.updated_at = datetime.utcnow()
    
    await cache.set(
        "dashboard:layout:default",
        layout.model_dump(mode="json"),
        ttl=86400 * 30  # Cache for 30 days
    )
    
    return layout


@router.post("/layout/reset", response_model=DashboardLayout)
async def reset_dashboard_layout(
    cache: RedisCache = Depends(get_cache)
):
    """Reset dashboard to default layout."""
    await cache.delete("dashboard:layout:default")
    
    return DashboardLayout(
        id=uuid4(),
        name="Default Layout",
        widgets=DEFAULT_WIDGETS,
        is_default=True,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )


@router.patch("/layout/widget/{widget_id}")
async def update_widget(
    widget_id: str,
    updates: dict,
    cache: RedisCache = Depends(get_cache)
):
    """Update a single widget's configuration."""
    cached_layout = await cache.get("dashboard:layout:default")
    
    if not cached_layout:
        cached_layout = DashboardLayout(
            id=uuid4(),
            name="Default Layout",
            widgets=DEFAULT_WIDGETS,
            is_default=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        ).model_dump(mode="json")
    
    # Find and update widget
    widgets = cached_layout.get("widgets", [])
    updated = False
    
    for widget in widgets:
        if widget["id"] == widget_id:
            if "position" in updates:
                widget["position"].update(updates["position"])
            if "is_visible" in updates:
                widget["is_visible"] = updates["is_visible"]
            if "settings" in updates:
                widget["settings"] = {**widget.get("settings", {}), **updates["settings"]}
            updated = True
            break
    
    if not updated:
        raise HTTPException(status_code=404, detail="Widget not found")
    
    cached_layout["updated_at"] = datetime.utcnow().isoformat()
    
    await cache.set(
        "dashboard:layout:default",
        cached_layout,
        ttl=86400 * 30
    )
    
    return {"status": "updated", "widget_id": widget_id}


# ============== Notifications ==============

@router.get("/notifications", response_model=NotificationFeed)
async def get_notifications(
    cache: RedisCache = Depends(get_cache)
):
    """
    Get aggregated notification feed, ranked by relevance.
    Combines notifications from all sources.
    """
    # Get notifications from various sources (cached)
    all_notifications = []
    
    # Get cached notifications
    sources = ["task", "calendar", "github", "device", "weather", "system"]
    
    for source in sources:
        cached = await cache.lrange(f"notifications:{source}", 0, 20)
        for notif_data in cached:
            if isinstance(notif_data, dict):
                try:
                    notif = Notification(
                        id=UUID(notif_data.get("id", str(uuid4()))),
                        source=NotificationSource(source),
                        title=notif_data.get("title", ""),
                        message=notif_data.get("message", ""),
                        priority=NotificationPriority(notif_data.get("priority", "medium")),
                        relevance_score=0.5,  # Will be recalculated
                        is_read=notif_data.get("is_read", False),
                        created_at=datetime.fromisoformat(notif_data.get("created_at", datetime.utcnow().isoformat()))
                    )
                    all_notifications.append(notif)
                except (ValueError, KeyError):
                    continue
    
    # If no notifications, add some defaults for demo
    if not all_notifications:
        all_notifications = _get_demo_notifications()
    
    # Rank notifications by relevance
    contexts = [
        NotificationContext(
            source=n.source,
            priority=n.priority,
            title=n.title,
            message=n.message,
            created_at=n.created_at,
            expires_at=n.expires_at,
            is_read=n.is_read
        )
        for n in all_notifications
    ]
    
    ranked = notification_ranker.rank_notifications(contexts)
    
    # Update relevance scores
    for i, (context, score) in enumerate(ranked):
        for notif in all_notifications:
            if notif.title == context.title and notif.created_at == context.created_at:
                notif.relevance_score = score
                break
    
    # Sort by relevance
    all_notifications.sort(key=lambda n: n.relevance_score, reverse=True)
    
    unread = sum(1 for n in all_notifications if not n.is_read)
    high_priority = sum(1 for n in all_notifications if n.priority in [NotificationPriority.HIGH, NotificationPriority.URGENT])
    
    return NotificationFeed(
        notifications=all_notifications[:50],  # Limit to 50
        unread_count=unread,
        high_priority_count=high_priority
    )


@router.post("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: UUID,
    cache: RedisCache = Depends(get_cache)
):
    """Mark a notification as read."""
    # In production, update in database
    # For now, just acknowledge
    return {"status": "read", "notification_id": str(notification_id)}


@router.post("/notifications/read-all")
async def mark_all_notifications_read(
    cache: RedisCache = Depends(get_cache)
):
    """Mark all notifications as read."""
    return {"status": "all_read"}


# ============== Helper Functions ==============

def _get_demo_notifications() -> List[Notification]:
    """Generate demo notifications for development."""
    now = datetime.utcnow()
    
    return [
        Notification(
            id=uuid4(),
            source=NotificationSource.TASK,
            title="Task deadline approaching",
            message="'Complete quarterly report' is due in 2 hours",
            priority=NotificationPriority.HIGH,
            relevance_score=0.9,
            is_read=False,
            created_at=now
        ),
        Notification(
            id=uuid4(),
            source=NotificationSource.DEVICE,
            title="Server latency alert",
            message="Web server ping time exceeded threshold (45ms vs 20ms avg)",
            priority=NotificationPriority.MEDIUM,
            relevance_score=0.7,
            is_read=False,
            created_at=now - timedelta(minutes=15)
        ),
        Notification(
            id=uuid4(),
            source=NotificationSource.WEATHER,
            title="Weather update",
            message="Rain expected this afternoon. Consider indoor activities.",
            priority=NotificationPriority.LOW,
            relevance_score=0.4,
            is_read=True,
            created_at=now - timedelta(hours=2)
        ),
        Notification(
            id=uuid4(),
            source=NotificationSource.GITHUB,
            title="PR needs review",
            message="Pull request #142 'Feature: Add user auth' awaiting your review",
            priority=NotificationPriority.MEDIUM,
            relevance_score=0.65,
            is_read=False,
            created_at=now - timedelta(hours=1)
        ),
        Notification(
            id=uuid4(),
            source=NotificationSource.CALENDAR,
            title="Upcoming meeting",
            message="Team standup in 30 minutes",
            priority=NotificationPriority.MEDIUM,
            relevance_score=0.8,
            is_read=False,
            created_at=now - timedelta(minutes=5)
        ),
    ]
