from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, List

class HouseEvent(BaseModel):
    id: str = Field(..., min_length=1, description="Unique event identifier")
    category: str = Field(..., description="House name")
    points: int = Field(..., ge=1, le=1000, description="Points awarded (1-1000)")
    timestamp: str = Field(..., description="ISO format timestamp")
    
    @validator('category')
    def validate_category(cls, v):
        valid_houses = ["Gryff", "Slyth", "Raven", "Huff"]
        if v not in valid_houses:
            raise ValueError(f"Invalid house. Must be one of: {valid_houses}")
        return v
    
    @validator('timestamp')
    def validate_timestamp(cls, v):
        try:
            # Handle both 'Z' and '+00:00' timezone formats
            if v.endswith('Z'):
                datetime.fromisoformat(v.replace('Z', '+00:00'))
            else:
                datetime.fromisoformat(v)
        except (ValueError, TypeError) as e:
            raise ValueError(f"Invalid timestamp format. Use ISO format: {e}")
        return v

class LeaderboardEntry(BaseModel):
    house: str
    total_points: int

class LeaderboardResponse(BaseModel):
    leaderboard: List[LeaderboardEntry]
    window: str
    last_updated: datetime