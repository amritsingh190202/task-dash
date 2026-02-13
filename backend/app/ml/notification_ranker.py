"""
Notification Ranking Algorithm
Ranks notifications by relevance using multiple signals.
"""
from datetime import datetime, timedelta
from typing import List, Optional
from dataclasses import dataclass
import numpy as np

from app.models.widget_schemas import NotificationSource, NotificationPriority


@dataclass
class NotificationContext:
    """Context for ranking a notification."""
    source: NotificationSource
    priority: NotificationPriority
    title: str
    message: str
    created_at: datetime
    expires_at: Optional[datetime]
    is_read: bool
    source_importance: float = 0.5  # User-defined source importance
    related_task_priority: Optional[float] = None  # If linked to a task


class NotificationRanker:
    """
    Relevance-based notification ranking.
    
    Ranks notifications by combining:
    1. Recency (newer = more relevant)
    2. Priority level
    3. Source importance (user preferences)
    4. Contextual signals (related tasks, etc.)
    5. Read status
    """
    
    def __init__(self):
        # Default weights
        self.weights = {
            "recency": 0.25,
            "priority": 0.30,
            "source": 0.20,
            "context": 0.15,
            "unread_boost": 0.10,
        }
        
        # Priority level scores
        self.priority_scores = {
            NotificationPriority.LOW: 0.25,
            NotificationPriority.MEDIUM: 0.50,
            NotificationPriority.HIGH: 0.75,
            NotificationPriority.URGENT: 1.00,
        }
        
        # Default source importance
        self.source_importance = {
            NotificationSource.TASK: 0.8,
            NotificationSource.CALENDAR: 0.85,
            NotificationSource.GITHUB: 0.6,
            NotificationSource.DEVICE: 0.9,
            NotificationSource.WEATHER: 0.4,
            NotificationSource.SYSTEM: 0.5,
        }
    
    def calculate_relevance(self, notification: NotificationContext) -> float:
        """
        Calculate relevance score for a single notification.
        
        Returns:
            Score between 0 and 1
        """
        recency_score = self._calculate_recency_score(notification)
        priority_score = self._calculate_priority_score(notification)
        source_score = self._calculate_source_score(notification)
        context_score = self._calculate_context_score(notification)
        unread_boost = 1.0 if not notification.is_read else 0.0
        
        # Weighted combination
        relevance = (
            recency_score * self.weights["recency"] +
            priority_score * self.weights["priority"] +
            source_score * self.weights["source"] +
            context_score * self.weights["context"] +
            unread_boost * self.weights["unread_boost"]
        )
        
        # Boost expiring notifications
        if notification.expires_at:
            time_until_expiry = (notification.expires_at - datetime.utcnow()).total_seconds()
            if 0 < time_until_expiry < 3600:  # Expires within 1 hour
                relevance = min(1.0, relevance + 0.2)
        
        return round(min(1.0, relevance), 3)
    
    def rank_notifications(
        self,
        notifications: List[NotificationContext]
    ) -> List[tuple]:
        """
        Rank a list of notifications by relevance.
        
        Returns:
            List of (notification, relevance_score) tuples, sorted by relevance
        """
        scored = [
            (notif, self.calculate_relevance(notif))
            for notif in notifications
        ]
        
        # Sort by relevance (descending)
        scored.sort(key=lambda x: x[1], reverse=True)
        
        return scored
    
    def _calculate_recency_score(self, notification: NotificationContext) -> float:
        """
        Score based on how recent the notification is.
        Uses exponential decay.
        """
        age = datetime.utcnow() - notification.created_at
        hours_old = age.total_seconds() / 3600
        
        if hours_old < 1:
            return 1.0
        elif hours_old < 6:
            return 0.9 - (0.1 * (hours_old - 1) / 5)
        elif hours_old < 24:
            return 0.8 - (0.2 * (hours_old - 6) / 18)
        elif hours_old < 72:
            return 0.6 - (0.3 * (hours_old - 24) / 48)
        elif hours_old < 168:  # 1 week
            return 0.3 - (0.2 * (hours_old - 72) / 96)
        else:
            return 0.1
    
    def _calculate_priority_score(self, notification: NotificationContext) -> float:
        """Score based on notification priority level."""
        return self.priority_scores.get(notification.priority, 0.5)
    
    def _calculate_source_score(self, notification: NotificationContext) -> float:
        """Score based on notification source."""
        base_score = self.source_importance.get(notification.source, 0.5)
        
        # Use user-defined importance if provided
        if notification.source_importance != 0.5:
            base_score = (base_score + notification.source_importance) / 2
        
        return base_score
    
    def _calculate_context_score(self, notification: NotificationContext) -> float:
        """Score based on contextual signals."""
        score = 0.5
        
        # Boost if related to a high-priority task
        if notification.related_task_priority is not None:
            score = notification.related_task_priority
        
        # Boost for actionable keywords
        text = f"{notification.title} {notification.message}".lower()
        actionable_keywords = ["action required", "respond", "approve", "review", "urgent"]
        
        for keyword in actionable_keywords:
            if keyword in text:
                score = min(1.0, score + 0.2)
                break
        
        return score


# Singleton instance
notification_ranker = NotificationRanker()
