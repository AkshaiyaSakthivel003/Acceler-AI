"""Dashboard schemas"""

from pydantic import BaseModel
from typing import List
from datetime import datetime


class DealsByStatus(BaseModel):
    pipeline: int = 0
    due_diligence: int = 0
    meeting_scheduled: int = 0
    closed: int = 0


class RecentEvent(BaseModel):
    id: int
    title: str
    date: datetime
    attendee_count: int

    class Config:
        from_attributes = True


class DashboardStats(BaseModel):
    """Aggregated stats for the dashboard"""
    total_startups: int
    total_investors: int
    total_deals: int
    total_invested: float
    deals_by_status: DealsByStatus
    recent_events: List[RecentEvent] = []
