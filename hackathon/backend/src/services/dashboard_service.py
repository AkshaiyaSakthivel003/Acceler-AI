"""Dashboard service — aggregated statistics"""

from sqlalchemy.orm import Session

from models.startup import Startup
from models.investor import Investor
from models.deal import Deal
from models.event import Event
from schemas.dashboard import DashboardStats, DealsByStatus


class DashboardService:
    def __init__(self, db: Session):
        self.db = db

    def get_stats(self) -> DashboardStats:
        total_startups = self.db.query(Startup).count()
        total_investors = self.db.query(Investor).count()
        total_deals = self.db.query(Deal).count()

        deals = self.db.query(Deal).all()
        total_invested = sum(d.amount for d in deals if d.status == "CLOSED")

        status_map = {"PIPELINE": 0, "DUE_DILIGENCE": 0, "MEETING_SCHEDULED": 0, "CLOSED": 0}
        for deal in deals:
            key = deal.status.upper()
            if key in status_map:
                status_map[key] += 1

        deals_by_status = DealsByStatus(
            pipeline=status_map["PIPELINE"],
            due_diligence=status_map["DUE_DILIGENCE"],
            meeting_scheduled=status_map["MEETING_SCHEDULED"],
            closed=status_map["CLOSED"],
        )

        recent_events = (
            self.db.query(Event)
            .order_by(Event.date.asc())
            .limit(5)
            .all()
        )

        return DashboardStats(
            total_startups=total_startups,
            total_investors=total_investors,
            total_deals=total_deals,
            total_invested=total_invested,
            deals_by_status=deals_by_status,
            recent_events=recent_events,
        )
