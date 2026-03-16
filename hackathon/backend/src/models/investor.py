"""Investor model"""

from datetime import datetime
from sqlalchemy import Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base


class Investor(Base):
    __tablename__ = "investors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    firm: Mapped[str] = mapped_column(String(200), nullable=False)
    investment_range: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g. "500K-2M"
    industries: Mapped[str] = mapped_column(String(500), nullable=False)        # comma-separated
    total_invested: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="investor")
    deals = relationship("Deal", back_populates="investor")
