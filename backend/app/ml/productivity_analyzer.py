"""
Productivity Analytics Engine
Analyzes task completion patterns and generates insights.
"""
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from collections import defaultdict
import numpy as np
from dataclasses import dataclass

from app.models.task_schemas import (
    ProductivityHeatmap, HeatmapDay, ProductivityStats,
    WeatherProductivityCorrelation
)
from app.models.widget_schemas import WeatherCondition


@dataclass
class CompletionRecord:
    """A task completion record for analysis."""
    completed_at: datetime
    estimated_minutes: Optional[int]
    actual_minutes: Optional[int]
    weather_condition: Optional[str]
    temperature: Optional[float]


class ProductivityAnalyzer:
    """
    Analyzes productivity patterns from task completion data.
    
    Features:
    - GitHub-style contribution heatmap
    - Time-of-day analysis
    - Weather correlation
    - Streak tracking
    """
    
    def __init__(self):
        self.day_names = [
            "Monday", "Tuesday", "Wednesday", "Thursday",
            "Friday", "Saturday", "Sunday"
        ]
    
    def generate_heatmap(
        self,
        completions: List[CompletionRecord],
        days: int = 365
    ) -> ProductivityHeatmap:
        """
        Generate GitHub-style productivity heatmap.
        
        Args:
            completions: List of task completion records
            days: Number of days to include (default 365)
            
        Returns:
            ProductivityHeatmap with daily completion data
        """
        # Count completions per day
        today = datetime.utcnow().date()
        start_date = today - timedelta(days=days - 1)
        
        daily_counts = defaultdict(int)
        for record in completions:
            date = record.completed_at.date()
            if start_date <= date <= today:
                daily_counts[date.isoformat()] += 1
        
        # Find max for level calculation
        max_count = max(daily_counts.values()) if daily_counts else 0
        
        # Generate day entries
        heatmap_days = []
        current_date = start_date
        
        while current_date <= today:
            date_str = current_date.isoformat()
            count = daily_counts.get(date_str, 0)
            
            # Calculate level (0-4 like GitHub)
            if count == 0:
                level = 0
            elif max_count > 0:
                level = min(4, int((count / max_count) * 4) + 1)
            else:
                level = 0
            
            heatmap_days.append(HeatmapDay(
                date=date_str,
                count=count,
                level=level
            ))
            current_date += timedelta(days=1)
        
        # Calculate streaks
        current_streak, longest_streak = self._calculate_streaks(heatmap_days)
        
        # Find most productive day
        day_totals = defaultdict(int)
        for record in completions:
            day_name = self.day_names[record.completed_at.weekday()]
            day_totals[day_name] += 1
        
        most_productive_day = max(day_totals, key=day_totals.get) if day_totals else None
        
        return ProductivityHeatmap(
            days=heatmap_days,
            total_tasks=sum(d.count for d in heatmap_days),
            streak_current=current_streak,
            streak_longest=longest_streak,
            most_productive_day=most_productive_day
        )
    
    def calculate_stats(
        self,
        completions: List[CompletionRecord]
    ) -> ProductivityStats:
        """
        Calculate overall productivity statistics.
        """
        now = datetime.utcnow()
        today = now.date()
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)
        
        # Filter by time periods
        today_completions = [c for c in completions if c.completed_at.date() == today]
        week_completions = [c for c in completions if c.completed_at.date() >= week_ago]
        month_completions = [c for c in completions if c.completed_at.date() >= month_ago]
        
        # Calculate average completion time
        completion_times = [
            c.actual_minutes for c in completions
            if c.actual_minutes is not None
        ]
        avg_time = np.mean(completion_times) if completion_times else 0.0
        
        # Calculate on-time rate
        on_time_count = 0
        total_with_estimate = 0
        for c in completions:
            if c.estimated_minutes and c.actual_minutes:
                total_with_estimate += 1
                if c.actual_minutes <= c.estimated_minutes * 1.2:  # 20% buffer
                    on_time_count += 1
        
        on_time_rate = (on_time_count / total_with_estimate * 100) if total_with_estimate > 0 else 0.0
        
        # Find most productive hour
        hour_counts = defaultdict(int)
        for c in completions:
            hour_counts[c.completed_at.hour] += 1
        
        most_productive_hour = max(hour_counts, key=hour_counts.get) if hour_counts else 10
        
        # Find most productive day
        day_counts = defaultdict(int)
        for c in completions:
            day_counts[self.day_names[c.completed_at.weekday()]] += 1
        
        most_productive_day = max(day_counts, key=day_counts.get) if day_counts else "Monday"
        
        return ProductivityStats(
            tasks_completed_today=len(today_completions),
            tasks_completed_week=len(week_completions),
            tasks_completed_month=len(month_completions),
            average_completion_time=round(avg_time, 1),
            on_time_rate=round(on_time_rate, 1),
            most_productive_hour=most_productive_hour,
            most_productive_day=most_productive_day
        )
    
    def analyze_weather_correlation(
        self,
        completions: List[CompletionRecord]
    ) -> List[WeatherProductivityCorrelation]:
        """
        Analyze correlation between weather and productivity.
        """
        # Group completions by weather condition
        weather_groups = defaultdict(list)
        
        for c in completions:
            if c.weather_condition:
                weather_groups[c.weather_condition].append(c.completed_at.date())
        
        # Count unique days and tasks per condition
        correlations = []
        
        for condition, dates in weather_groups.items():
            # Count tasks per day
            daily_counts = defaultdict(int)
            for date in dates:
                daily_counts[date] += 1
            
            avg_tasks = np.mean(list(daily_counts.values())) if daily_counts else 0
            sample_size = len(daily_counts)
            
            # Calculate productivity index (relative to overall average)
            all_daily_counts = defaultdict(int)
            for c in completions:
                all_daily_counts[c.completed_at.date()] += 1
            overall_avg = np.mean(list(all_daily_counts.values())) if all_daily_counts else 1
            
            productivity_index = min(1.0, avg_tasks / overall_avg) if overall_avg > 0 else 0.5
            
            correlations.append(WeatherProductivityCorrelation(
                weather_condition=condition,
                average_tasks_completed=round(avg_tasks, 2),
                sample_size=sample_size,
                productivity_index=round(productivity_index, 3)
            ))
        
        # Sort by productivity index
        correlations.sort(key=lambda x: x.productivity_index, reverse=True)
        
        return correlations
    
    def _calculate_streaks(self, days: List[HeatmapDay]) -> Tuple[int, int]:
        """Calculate current and longest completion streaks."""
        if not days:
            return 0, 0
        
        # Reverse to start from most recent
        days = list(reversed(days))
        
        current_streak = 0
        longest_streak = 0
        temp_streak = 0
        
        for i, day in enumerate(days):
            if day.count > 0:
                temp_streak += 1
                if i < len(days) - 1:
                    # Check if next day (earlier) also has completions
                    pass
            else:
                if temp_streak > longest_streak:
                    longest_streak = temp_streak
                if i == 0 or (i > 0 and current_streak == 0):
                    current_streak = temp_streak
                temp_streak = 0
        
        # Final check
        if temp_streak > longest_streak:
            longest_streak = temp_streak
        if current_streak == 0:
            current_streak = temp_streak if days[0].count > 0 else 0
        
        # Recalculate current streak properly
        current_streak = 0
        for day in days:
            if day.count > 0:
                current_streak += 1
            else:
                break
        
        return current_streak, max(longest_streak, current_streak)


# Singleton instance
productivity_analyzer = ProductivityAnalyzer()
