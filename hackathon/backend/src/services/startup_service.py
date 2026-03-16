"""Startup service — CRUD and AI analysis update"""

import json
from typing import List, Optional
from sqlalchemy.orm import Session

from models.user import User
from models.startup import Startup
from schemas.startup import StartupCreate


class StartupService:
    def __init__(self, db: Session):
        self.db = db

    def get_all(
        self,
        industry: Optional[str] = None,
        stage: Optional[str] = None,
        min_score: Optional[float] = None,
    ) -> List[Startup]:
        q = self.db.query(Startup)
        if industry:
            q = q.filter(Startup.industry.ilike(f"%{industry}%"))
        if stage:
            q = q.filter(Startup.stage == stage)
        if min_score is not None:
            q = q.filter(Startup.ai_score >= min_score)
        return q.order_by(Startup.created_at.desc()).all()

    def get_by_id(self, startup_id: int) -> Optional[Startup]:
        return self.db.query(Startup).filter(Startup.id == startup_id).first()

    def create(self, data: StartupCreate) -> Startup:
        user = self.db.query(User).filter(User.email == data.email).first()
        if not user:
            user = User(email=data.email, name=data.name, role="STARTUP")
            self.db.add(user)
            self.db.flush()

        startup = Startup(
            user_id=user.id,
            name=data.name,
            description=data.description,
            stage=data.stage,
            industry=data.industry,
            funding_goal=data.funding_goal,
        )
        self.db.add(startup)
        self.db.commit()
        self.db.refresh(startup)
        return startup

    def update_ai_analysis(
        self,
        startup_id: int,
        score: float,
        analysis: dict,
        pitch_deck_url: Optional[str] = None,
    ) -> Optional[Startup]:
        startup = self.get_by_id(startup_id)
        if not startup:
            return None
        startup.ai_score = score
        startup.ai_analysis = json.dumps(analysis)
        if pitch_deck_url:
            startup.pitch_deck_url = pitch_deck_url
        self.db.commit()
        self.db.refresh(startup)
        return startup
