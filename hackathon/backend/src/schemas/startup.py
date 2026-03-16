"""Startup schemas"""

from pydantic import BaseModel, Field, EmailStr
from typing import Optional, Any
from datetime import datetime


class StartupCreate(BaseModel):
    """Schema for creating a startup"""
    email: str = Field(..., description="Founder email")
    name: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1)
    stage: str = Field(..., description="Pre-Seed | Seed | Series A | Series B | Series C")
    industry: str = Field(..., max_length=100)
    funding_goal: float = Field(..., gt=0)


class StartupResponse(BaseModel):
    """Schema for startup response"""
    id: int
    name: str
    description: str
    stage: str
    industry: str
    funding_goal: float
    ai_score: Optional[float] = None
    ai_analysis: Optional[Any] = None
    pitch_deck_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
