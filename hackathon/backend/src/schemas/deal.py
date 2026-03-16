"""Deal schemas"""

from pydantic import BaseModel, Field
from typing import Optional, Dict
from datetime import datetime


class StartupInfo(BaseModel):
    id: int
    name: str
    industry: str

    class Config:
        from_attributes = True


class DealCreate(BaseModel):
    """Schema for creating a deal"""
    startup_id: int
    investor_id: int
    amount: float = Field(..., gt=0)
    status: str = Field(default="PIPELINE")


class DealResponse(BaseModel):
    """Schema for deal response"""
    id: int
    startup_id: int
    investor_id: int
    amount: float
    status: str
    created_at: datetime
    startup: Optional[StartupInfo] = None

    class Config:
        from_attributes = True
