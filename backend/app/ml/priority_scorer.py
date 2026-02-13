"""
Smart Priority Scoring Algorithm
Uses NLP, deadline analysis, and historical patterns to compute task priority.
"""
import re
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Tuple
import numpy as np
from dataclasses import dataclass

from app.core.config import settings
from app.models.task_schemas import PriorityBreakdown, TaskPriority


# Urgency keywords with weights
URGENCY_KEYWORDS = {
    "critical": (["critical", "emergency", "crisis", "urgent", "asap", "immediately"], 1.0),
    "high": (["important", "priority", "deadline", "due", "required", "must", "essential"], 0.75),
    "medium": (["should", "needed", "review", "update", "check", "follow-up"], 0.5),
    "low": (["maybe", "consider", "optional", "someday", "when possible", "nice to have"], 0.25),
}

# Action verbs that indicate importance
ACTION_KEYWORDS = {
    "fix": 0.8, "resolve": 0.8, "debug": 0.7, "patch": 0.7,
    "submit": 0.7, "deliver": 0.8, "complete": 0.6, "finish": 0.6,
    "meet": 0.7, "call": 0.6, "present": 0.7, "deploy": 0.8,
}


@dataclass
class TaskContext:
    """Context data for priority calculation."""
    title: str
    description: Optional[str]
    manual_priority: TaskPriority
    due_date: Optional[datetime]
    created_at: datetime
    estimated_minutes: Optional[int]
    dependency_count: int = 0
    dependent_count: int = 0  # Tasks waiting on this one
    subtask_count: int = 0
    completed_subtask_count: int = 0
    historical_avg_completion_time: Optional[float] = None
    similar_tasks_overdue_rate: float = 0.0


class PriorityScorer:
    """
    Smart Priority Scoring Engine
    
    Calculates a priority score (0-1) based on:
    1. Deadline proximity and urgency
    2. NLP keyword extraction
    3. Historical completion patterns
    4. Dependency chains
    """
    
    def __init__(self):
        self.weights = {
            "deadline": settings.PRIORITY_WEIGHT_DEADLINE,
            "keywords": settings.PRIORITY_WEIGHT_KEYWORDS,
            "history": settings.PRIORITY_WEIGHT_HISTORY,
            "dependencies": settings.PRIORITY_WEIGHT_DEPENDENCIES,
        }
    
    def calculate_priority(self, context: TaskContext) -> Tuple[float, PriorityBreakdown]:
        """
        Calculate the smart priority score for a task.
        
        Returns:
            Tuple of (final_score, breakdown)
        """
        # Calculate individual component scores
        deadline_score = self._calculate_deadline_score(context)
        keyword_score = self._calculate_keyword_score(context)
        history_score = self._calculate_history_score(context)
        dependency_score = self._calculate_dependency_score(context)
        
        # Apply manual priority boost
        manual_boost = self._get_manual_priority_boost(context.manual_priority)
        
        # Weighted combination
        raw_score = (
            deadline_score * self.weights["deadline"] +
            keyword_score * self.weights["keywords"] +
            history_score * self.weights["history"] +
            dependency_score * self.weights["dependencies"]
        )
        
        # Apply manual boost (up to 20% adjustment)
        final_score = min(1.0, raw_score + (manual_boost * 0.2))
        
        # Generate explanation
        explanation = self._generate_explanation(
            deadline_score, keyword_score, history_score, 
            dependency_score, context
        )
        
        breakdown = PriorityBreakdown(
            deadline_score=round(deadline_score, 3),
            keyword_score=round(keyword_score, 3),
            history_score=round(history_score, 3),
            dependency_score=round(dependency_score, 3),
            final_score=round(final_score, 3),
            explanation=explanation
        )
        
        return final_score, breakdown
    
    def _calculate_deadline_score(self, context: TaskContext) -> float:
        """
        Score based on deadline proximity.
        Uses exponential decay for urgency as deadline approaches.
        """
        if not context.due_date:
            return 0.3  # Default score for tasks without deadlines
        
        now = datetime.utcnow()
        time_until_due = (context.due_date - now).total_seconds()
        hours_until_due = time_until_due / 3600
        
        if hours_until_due < 0:
            # Overdue - maximum urgency
            return 1.0
        elif hours_until_due <= 24:
            # Due within 24 hours - high urgency
            return 0.9 + (0.1 * (1 - hours_until_due / 24))
        elif hours_until_due <= 72:
            # Due within 3 days
            return 0.7 + (0.2 * (1 - (hours_until_due - 24) / 48))
        elif hours_until_due <= 168:
            # Due within 1 week
            return 0.5 + (0.2 * (1 - (hours_until_due - 72) / 96))
        elif hours_until_due <= 720:
            # Due within 1 month
            return 0.2 + (0.3 * (1 - (hours_until_due - 168) / 552))
        else:
            # Far future deadline
            return 0.1
    
    def _calculate_keyword_score(self, context: TaskContext) -> float:
        """
        Score based on urgency keywords extracted via NLP.
        """
        text = f"{context.title} {context.description or ''}".lower()
        
        max_urgency_score = 0.0
        keyword_matches = []
        
        # Check urgency keywords
        for level, (keywords, score) in URGENCY_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text:
                    if score > max_urgency_score:
                        max_urgency_score = score
                    keyword_matches.append((keyword, score))
        
        # Check action keywords
        action_score = 0.0
        for keyword, score in ACTION_KEYWORDS.items():
            if re.search(rf'\b{keyword}\b', text):
                action_score = max(action_score, score)
        
        # Combine scores (60% urgency, 40% action)
        combined_score = (max_urgency_score * 0.6) + (action_score * 0.4)
        
        return min(1.0, combined_score)
    
    def _calculate_history_score(self, context: TaskContext) -> float:
        """
        Score based on historical completion patterns.
        Tasks similar to frequently overdue tasks get higher priority.
        """
        base_score = 0.5
        
        # Adjust based on overdue rate of similar tasks
        if context.similar_tasks_overdue_rate > 0:
            base_score += context.similar_tasks_overdue_rate * 0.3
        
        # Adjust based on estimated vs historical completion time
        if context.estimated_minutes and context.historical_avg_completion_time:
            ratio = context.estimated_minutes / context.historical_avg_completion_time
            if ratio < 0.8:
                # Task seems easier than average
                base_score -= 0.1
            elif ratio > 1.2:
                # Task seems harder than average
                base_score += 0.1
        
        # Adjust based on subtask completion progress
        if context.subtask_count > 0:
            progress = context.completed_subtask_count / context.subtask_count
            # Boost priority for tasks that are almost done
            if progress > 0.7:
                base_score += 0.15
            elif progress > 0.5:
                base_score += 0.1
        
        return min(1.0, max(0.0, base_score))
    
    def _calculate_dependency_score(self, context: TaskContext) -> float:
        """
        Score based on dependency relationships.
        Tasks that block others get higher priority.
        """
        base_score = 0.3
        
        # Boost if other tasks depend on this one
        if context.dependent_count > 0:
            # Logarithmic scaling for dependents
            dependent_boost = min(0.5, 0.15 * np.log1p(context.dependent_count))
            base_score += dependent_boost
        
        # Slight reduction if this task has unfinished dependencies
        # (can't fully complete until dependencies are done)
        if context.dependency_count > 0:
            base_score -= 0.05 * min(3, context.dependency_count)
        
        return min(1.0, max(0.0, base_score))
    
    def _get_manual_priority_boost(self, priority: TaskPriority) -> float:
        """Get boost factor from manual priority."""
        boosts = {
            TaskPriority.LOW: -0.5,
            TaskPriority.MEDIUM: 0.0,
            TaskPriority.HIGH: 0.5,
            TaskPriority.CRITICAL: 1.0,
        }
        return boosts.get(priority, 0.0)
    
    def _generate_explanation(
        self,
        deadline_score: float,
        keyword_score: float,
        history_score: float,
        dependency_score: float,
        context: TaskContext
    ) -> str:
        """Generate human-readable explanation of priority."""
        factors = []
        
        # Deadline factor
        if context.due_date:
            now = datetime.utcnow()
            if context.due_date < now:
                factors.append("⚠️ Task is overdue")
            elif (context.due_date - now).days <= 1:
                factors.append("🔥 Due within 24 hours")
            elif (context.due_date - now).days <= 3:
                factors.append("📅 Due within 3 days")
        
        # Keyword factor
        if keyword_score > 0.7:
            factors.append("🚨 Contains urgent keywords")
        elif keyword_score > 0.4:
            factors.append("📌 Contains important keywords")
        
        # Dependency factor
        if context.dependent_count > 0:
            factors.append(f"🔗 Blocks {context.dependent_count} other task(s)")
        
        # Progress factor
        if context.subtask_count > 0:
            progress = context.completed_subtask_count / context.subtask_count
            if progress > 0.7:
                factors.append(f"✅ Almost complete ({int(progress * 100)}%)")
        
        if not factors:
            factors.append("📋 Standard priority task")
        
        return " | ".join(factors)


def extract_keywords(text: str) -> List[str]:
    """
    Extract relevant keywords from task text.
    Simple keyword extraction without heavy NLP dependencies.
    """
    # Clean and tokenize
    text = text.lower()
    words = re.findall(r'\b[a-z]{3,}\b', text)
    
    # Common stopwords to filter
    stopwords = {
        'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all',
        'can', 'had', 'her', 'was', 'one', 'our', 'out', 'has',
        'have', 'been', 'from', 'they', 'this', 'that', 'with',
        'will', 'would', 'could', 'should', 'what', 'when', 'where',
        'which', 'while', 'about', 'into', 'through', 'during',
        'before', 'after', 'above', 'below', 'between', 'under'
    }
    
    # Filter and deduplicate
    keywords = []
    seen = set()
    
    for word in words:
        if word not in stopwords and word not in seen:
            # Check if it's an urgency or action keyword
            is_important = False
            for _, (kws, _) in URGENCY_KEYWORDS.items():
                if word in kws:
                    is_important = True
                    break
            if word in ACTION_KEYWORDS:
                is_important = True
            
            if is_important or len(keywords) < 10:
                keywords.append(word)
                seen.add(word)
    
    return keywords[:15]  # Limit to 15 keywords


# Singleton scorer instance
priority_scorer = PriorityScorer()
