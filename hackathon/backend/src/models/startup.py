"""Startup model"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Integer, String, Float, Text, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base


class Startup(Base):
    __tablename__ = "startups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    stage: Mapped[str] = mapped_column(String(50), nullable=False)  # Pre-Seed, Seed, Series A…
    industry: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    funding_goal: Mapped[float] = mapped_column(Float, nullable=False)
    ai_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    ai_analysis: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON string
    pitch_deck_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="startup")
    deals = relationship("Deal", back_populates="startup")
    pitch_analyses = relationship("PitchAnalysis", back_populates="startup")
