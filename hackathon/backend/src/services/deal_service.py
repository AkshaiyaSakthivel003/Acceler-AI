"""Deal service — CRUD"""

from typing import List
from sqlalchemy.orm import Session

from models.deal import Deal
from schemas.deal import DealCreate


class DealService:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[Deal]:
        return (
            self.db.query(Deal)
            .order_by(Deal.created_at.desc())
            .all()
        )

    def create(self, data: DealCreate) -> Deal:
        deal = Deal(
            startup_id=data.startup_id,
            investor_id=data.investor_id,
            amount=data.amount,
            status=data.status if data.status else "PIPELINE",
        )
        self.db.add(deal)
        self.db.commit()
        self.db.refresh(deal)
        return deal
