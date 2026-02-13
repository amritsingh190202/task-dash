"""
Weather & Productivity Analytics API Router
Real-time weather with productivity correlation analysis.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from datetime import datetime, timedelta
import httpx

from app.db.database import get_db
from app.db.redis_cache import get_cache, RedisCache
from app.core.config import settings
from app.models.task_models import TaskCompletionLog
from app.models.task_schemas import (
    ProductivityHeatmap, ProductivityStats, WeatherProductivityCorrelation
)
from app.models.widget_schemas import (
    CurrentWeather, DailyForecast, WeatherResponse,
    WeatherCondition, WeatherProductivityReport
)
from app.ml.productivity_analyzer import productivity_analyzer, CompletionRecord


router = APIRouter(prefix="/weather", tags=["Weather"])


# ============== Weather Data ==============

@router.get("", response_model=WeatherResponse)
async def get_weather(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    cache: RedisCache = Depends(get_cache)
):
    """
    Get current weather and 7-day forecast.
    Includes productivity insights based on historical data.
    """
    cache_key = f"weather:{lat:.2f}:{lon:.2f}"
    
    # Check cache first
    cached = await cache.get(cache_key)
    if cached:
        return WeatherResponse(**cached)
    
    # Fetch from API (mock data if no API key)
    if settings.OPENWEATHER_API_KEY:
        weather_data = await _fetch_openweather(lat, lon)
    else:
        weather_data = _get_mock_weather()
    
    # Cache for 30 minutes
    await cache.set(cache_key, weather_data.model_dump(), ttl=1800)
    
    return weather_data


@router.get("/productivity-correlation", response_model=WeatherProductivityReport)
async def get_weather_productivity_correlation(
    days: int = Query(90, ge=7, le=365),
    db: AsyncSession = Depends(get_db)
):
    """
    Analyze how weather conditions correlate with task productivity.
    Returns insights about best/worst conditions for productivity.
    """
    since = datetime.utcnow() - timedelta(days=days)
    
    # Get completion logs with weather data
    query = select(TaskCompletionLog).where(
        TaskCompletionLog.completed_at >= since,
        TaskCompletionLog.weather_condition.isnot(None)
    )
    
    result = await db.execute(query)
    logs = result.scalars().all()
    
    if not logs:
        # Return default response with no data
        return WeatherProductivityReport(
            correlations=[],
            best_condition=WeatherCondition.CLEAR,
            worst_condition=WeatherCondition.RAIN,
            insight="Not enough data to analyze weather-productivity correlation. Keep completing tasks to build up data!",
            data_period_days=days
        )
    
    # Convert to CompletionRecord format
    records = [
        CompletionRecord(
            completed_at=log.completed_at,
            estimated_minutes=log.estimated_minutes,
            actual_minutes=log.actual_minutes,
            weather_condition=log.weather_condition,
            temperature=log.temperature
        )
        for log in logs
    ]
    
    # Analyze correlations
    correlations = productivity_analyzer.analyze_weather_correlation(records)
    
    if not correlations:
        return WeatherProductivityReport(
            correlations=[],
            best_condition=WeatherCondition.CLEAR,
            worst_condition=WeatherCondition.RAIN,
            insight="Not enough weather data recorded with task completions.",
            data_period_days=days
        )
    
    best = correlations[0]
    worst = correlations[-1]
    
    # Generate insight
    insight = _generate_weather_insight(best, worst, len(logs))
    
    return WeatherProductivityReport(
        correlations=correlations,
        best_condition=WeatherCondition(best.weather_condition),
        worst_condition=WeatherCondition(worst.weather_condition),
        insight=insight,
        data_period_days=days
    )


# ============== Productivity Analytics ==============

@router.get("/productivity/heatmap", response_model=ProductivityHeatmap)
async def get_productivity_heatmap(
    days: int = Query(365, ge=30, le=365),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate GitHub-style productivity heatmap.
    Shows task completion density over time.
    """
    since = datetime.utcnow() - timedelta(days=days)
    
    query = select(TaskCompletionLog).where(
        TaskCompletionLog.completed_at >= since
    )
    
    result = await db.execute(query)
    logs = result.scalars().all()
    
    records = [
        CompletionRecord(
            completed_at=log.completed_at,
            estimated_minutes=log.estimated_minutes,
            actual_minutes=log.actual_minutes,
            weather_condition=log.weather_condition,
            temperature=log.temperature
        )
        for log in logs
    ]
    
    heatmap = productivity_analyzer.generate_heatmap(records, days)
    
    return heatmap


@router.get("/productivity/stats", response_model=ProductivityStats)
async def get_productivity_stats(
    db: AsyncSession = Depends(get_db)
):
    """Get overall productivity statistics."""
    # Get all completion logs
    query = select(TaskCompletionLog)
    result = await db.execute(query)
    logs = result.scalars().all()
    
    records = [
        CompletionRecord(
            completed_at=log.completed_at,
            estimated_minutes=log.estimated_minutes,
            actual_minutes=log.actual_minutes,
            weather_condition=log.weather_condition,
            temperature=log.temperature
        )
        for log in logs
    ]
    
    stats = productivity_analyzer.calculate_stats(records)
    
    return stats


# ============== Helper Functions ==============

async def _fetch_openweather(lat: float, lon: float) -> WeatherResponse:
    """Fetch weather data from OpenWeatherMap API."""
    async with httpx.AsyncClient() as client:
        # Current weather
        current_url = f"https://api.openweathermap.org/data/2.5/weather"
        current_resp = await client.get(current_url, params={
            "lat": lat,
            "lon": lon,
            "appid": settings.OPENWEATHER_API_KEY,
            "units": "metric"
        })
        current_data = current_resp.json()
        
        # Forecast
        forecast_url = f"https://api.openweathermap.org/data/2.5/forecast/daily"
        forecast_resp = await client.get(forecast_url, params={
            "lat": lat,
            "lon": lon,
            "appid": settings.OPENWEATHER_API_KEY,
            "units": "metric",
            "cnt": 7
        })
        forecast_data = forecast_resp.json()
    
    # Map condition
    condition = _map_weather_condition(current_data.get("weather", [{}])[0].get("main", ""))
    
    current = CurrentWeather(
        condition=condition,
        temperature=current_data.get("main", {}).get("temp", 20),
        feels_like=current_data.get("main", {}).get("feels_like", 20),
        humidity=current_data.get("main", {}).get("humidity", 50),
        wind_speed=current_data.get("wind", {}).get("speed", 0) * 3.6,  # m/s to km/h
        wind_direction=_get_wind_direction(current_data.get("wind", {}).get("deg", 0)),
        pressure=current_data.get("main", {}).get("pressure", 1013),
        visibility=current_data.get("visibility", 10000) / 1000,
        uv_index=0,  # Not in free tier
        description=current_data.get("weather", [{}])[0].get("description", ""),
        icon=current_data.get("weather", [{}])[0].get("icon", "01d"),
        updated_at=datetime.utcnow()
    )
    
    # Parse forecast
    forecasts = []
    for day in forecast_data.get("list", [])[:7]:
        dt = datetime.fromtimestamp(day.get("dt", 0))
        forecasts.append(DailyForecast(
            date=dt.strftime("%Y-%m-%d"),
            day_name=dt.strftime("%A"),
            condition=_map_weather_condition(day.get("weather", [{}])[0].get("main", "")),
            temp_high=day.get("temp", {}).get("max", 25),
            temp_low=day.get("temp", {}).get("min", 15),
            humidity=day.get("humidity", 50),
            precipitation_chance=int(day.get("pop", 0) * 100),
            description=day.get("weather", [{}])[0].get("description", ""),
            icon=day.get("weather", [{}])[0].get("icon", "01d")
        ))
    
    return WeatherResponse(
        location=current_data.get("name", "Unknown"),
        current=current,
        forecast=forecasts
    )


def _get_mock_weather() -> WeatherResponse:
    """Return mock weather data for development."""
    now = datetime.utcnow()
    
    current = CurrentWeather(
        condition=WeatherCondition.PARTLY_CLOUDY,
        temperature=22.5,
        feels_like=23.0,
        humidity=65,
        wind_speed=12.5,
        wind_direction="NE",
        pressure=1015,
        visibility=10.0,
        uv_index=5,
        description="Partly cloudy with mild temperatures",
        icon="02d",
        updated_at=now
    )
    
    forecasts = []
    conditions = [
        WeatherCondition.CLEAR, WeatherCondition.CLOUDY,
        WeatherCondition.RAIN, WeatherCondition.CLEAR,
        WeatherCondition.PARTLY_CLOUDY, WeatherCondition.CLEAR,
        WeatherCondition.CLOUDY
    ]
    
    for i in range(7):
        dt = now + timedelta(days=i)
        forecasts.append(DailyForecast(
            date=dt.strftime("%Y-%m-%d"),
            day_name=dt.strftime("%A"),
            condition=conditions[i],
            temp_high=24 + i - 3,
            temp_low=14 + i - 3,
            humidity=60 + (i * 5) % 20,
            precipitation_chance=20 if conditions[i] == WeatherCondition.RAIN else 5,
            description=f"Expected {conditions[i].value} conditions",
            icon="01d" if conditions[i] == WeatherCondition.CLEAR else "03d"
        ))
    
    return WeatherResponse(
        location="Development City",
        current=current,
        forecast=forecasts,
        productivity_insight="Based on historical data, partly cloudy days like today tend to be great for focused work!"
    )


def _map_weather_condition(main: str) -> WeatherCondition:
    """Map OpenWeatherMap condition to our enum."""
    mapping = {
        "Clear": WeatherCondition.CLEAR,
        "Clouds": WeatherCondition.CLOUDY,
        "Rain": WeatherCondition.RAIN,
        "Drizzle": WeatherCondition.DRIZZLE,
        "Thunderstorm": WeatherCondition.THUNDERSTORM,
        "Snow": WeatherCondition.SNOW,
        "Fog": WeatherCondition.FOG,
        "Mist": WeatherCondition.FOG,
    }
    return mapping.get(main, WeatherCondition.CLEAR)


def _get_wind_direction(degrees: int) -> str:
    """Convert wind degrees to direction string."""
    directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    index = round(degrees / 45) % 8
    return directions[index]


def _generate_weather_insight(
    best: WeatherProductivityCorrelation,
    worst: WeatherProductivityCorrelation,
    sample_size: int
) -> str:
    """Generate human-readable weather productivity insight."""
    diff = best.productivity_index - worst.productivity_index
    
    if diff < 0.1:
        return f"Based on {sample_size} completed tasks, your productivity is consistent across different weather conditions. Weather doesn't seem to significantly impact your work patterns."
    elif diff < 0.3:
        return f"You're slightly more productive during {best.weather_condition} weather (avg {best.average_tasks_completed:.1f} tasks/day) compared to {worst.weather_condition} (avg {worst.average_tasks_completed:.1f} tasks/day). Consider this when planning your week!"
    else:
        return f"Weather significantly affects your productivity! You complete {best.average_tasks_completed:.1f} tasks/day on {best.weather_condition} days, but only {worst.average_tasks_completed:.1f} on {worst.weather_condition} days. Try scheduling important work on {best.weather_condition} days when possible."
