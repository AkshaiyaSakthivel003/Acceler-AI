"""
FastAPI dependency injection — provides typed service instances to routes.

Usage in a route:
    async def my_route(db: DatabaseDep, startup_service: StartupServiceDep): ...
"""

from typing import Annotated
from fastapi import Depends
from sqlalchemy.orm import Session

from core.database import get_db
from core.config import get_settings, Settings
from services.startup_service import StartupService
from services.deal_service import DealService
from services.dashboard_service import DashboardService
from services.ai_analyzer_service import AIAnalyzerService
from services.ai_summariser_service import AISummariserService


# ── Database ───────────────────────────────────────────────────────────────────

DatabaseDep = Annotated[Session, Depends(get_db)]


# ── Settings ───────────────────────────────────────────────────────────────────

def get_settings_dep() -> Settings:
    return get_settings()

SettingsDep = Annotated[Settings, Depends(get_settings_dep)]


# ── AI services (singleton-ish via lru_cache on settings) ─────────────────────

def get_ai_analyzer(settings: SettingsDep) -> AIAnalyzerService:
    return AIAnalyzerService(settings)

def get_ai_summariser(settings: SettingsDep) -> AISummariserService:
    return AISummariserService(settings)

AIAnalyzerDep  = Annotated[AIAnalyzerService,  Depends(get_ai_analyzer)]
AISummariserDep = Annotated[AISummariserService, Depends(get_ai_summariser)]


# ── Business-logic services ────────────────────────────────────────────────────

def get_startup_service(db: DatabaseDep) -> StartupService:
    return StartupService(db)

def get_deal_service(db: DatabaseDep) -> DealService:
    return DealService(db)

def get_dashboard_service(db: DatabaseDep) -> DashboardService:
    return DashboardService(db)

StartupServiceDep   = Annotated[StartupService,   Depends(get_startup_service)]
DealServiceDep      = Annotated[DealService,      Depends(get_deal_service)]
DashboardServiceDep = Annotated[DashboardService, Depends(get_dashboard_service)]
