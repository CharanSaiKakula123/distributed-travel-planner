"""
Pydantic models for API request and response validation.

These models define the shape of data that flows in and out of the API.
FastAPI uses them to:
1. Validate incoming JSON requests
2. Serialize outgoing JSON responses
3. Auto-generate Swagger UI documentation
"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, validator


class TripPreferences(BaseModel):
    """User-selected travel preferences."""
    museums: bool = False
    outdoor: bool = False
    restaurants: bool = False
    attractions: bool = False


class TripCreateRequest(BaseModel):
    """Request body for creating a new trip plan."""
    destination: str = Field(..., min_length=1, max_length=100)
    origin: str = Field(..., min_length=1, max_length=100)
    num_days: int = Field(..., ge=1, le=30)
    num_travelers: int = Field(..., ge=1, le=10)
    budget: float = Field(..., ge=0)
    preferences: TripPreferences

    @validator("destination", "origin")
    def not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("Field cannot be empty")
        return v.strip()


class TripResponse(BaseModel):
    """Response returned after creating a trip."""
    trip_id: str
    status: str
    message: str


class TripStatusResponse(BaseModel):
    """Response for checking trip status and results."""
    trip_id: str
    destination: str
    origin: str
    num_days: int
    num_travelers: int
    budget: float
    preferences: dict
    status: str
    created_at: datetime
    updated_at: datetime
    itinerary: Optional[dict] = None
    task_results: Optional[dict] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    services: dict
