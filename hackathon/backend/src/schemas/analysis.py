"""Analysis schemas"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class AnalysisResponse(BaseModel):
    """Schema for pitch analysis response"""
    id: int
    startup_id: int
    score: float
    strengths: Optional[Any] = None   # JSON string or list
    weaknesses: Optional[Any] = None  # JSON string or list
    suggestions: Optional[Any] = None # JSON string or dict
    summary: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
