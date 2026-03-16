"""PitchAnalysis model — stores AI analysis results for a startup's pitch deck"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Integer, Float, Text, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base


class PitchAnalysis(Base):
    __tablename__ = "pitch_analyses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    startup_id: Mapped[int] = mapped_column(Integer, ForeignKey("startups.id"), nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    strengths: Mapped[Optional[str]] = mapped_column(Text, nullable=True)    # JSON array string
    weaknesses: Mapped[Optional[str]] = mapped_column(Text, nullable=True)   # JSON array string
    suggestions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON object string
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    startup = relationship("Startup", back_populates="pitch_analyses")
