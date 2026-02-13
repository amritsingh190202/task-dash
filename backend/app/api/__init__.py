"""API routers module."""
from app.api.tasks import router as tasks_router
from app.api.devices import router as devices_router
from app.api.weather import router as weather_router
from app.api.dashboard import router as dashboard_router

__all__ = [
    "tasks_router",
    "devices_router", 
    "weather_router",
    "dashboard_router"
]
