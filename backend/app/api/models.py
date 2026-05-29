"""Pydantic request/response models for the API."""
from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator
import re


class BirthDetailsInput(BaseModel):
    date: str = Field(..., description="Birth date in YYYY-MM-DD format")
    time: Optional[str] = Field(None, description="Birth time in HH:MM (24h) format")
    place: str = Field(..., description="Birth place name")

    @field_validator("date")
    @classmethod
    def validate_date(cls, v: str) -> str:
        from datetime import datetime
        try:
            dt = datetime.strptime(v, "%Y-%m-%d")
            if dt.year < 1900 or dt.year > 2025:
                raise ValueError("Birth year must be between 1900 and 2025")
        except ValueError as e:
            raise ValueError(f"Invalid date format: {e}")
        return v

    @field_validator("time")
    @classmethod
    def validate_time(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        if not re.match(r"^\d{2}:\d{2}$", v):
            raise ValueError("Time must be in HH:MM format")
        h, m = map(int, v.split(":"))
        if not (0 <= h <= 23 and 0 <= m <= 59):
            raise ValueError("Invalid time value")
        return v

    @field_validator("place")
    @classmethod
    def validate_place(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Place cannot be empty")
        if len(v) > 200:
            raise ValueError("Place name too long")
        return v


class ChatMessage(BaseModel):
    role: str = Field(..., description="'user' or 'assistant'")
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: str = Field(..., description="Unique session identifier")
    birth_details: Optional[BirthDetailsInput] = None


class SessionCreateRequest(BaseModel):
    birth_details: Optional[BirthDetailsInput] = None


class SessionResponse(BaseModel):
    session_id: str
    birth_details: Optional[Dict[str, Any]] = None
    chart_computed: bool = False
