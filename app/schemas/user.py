"""User schemas for request/response validation."""
from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict, Field
from uuid import UUID
from datetime import datetime


class UserCreate(BaseModel):
    """Schema for user registration."""
    email: EmailStr = Field(..., examples=["user@example.com"], description="Unique email address")
    name: str = Field(..., min_length=1, max_length=100, examples=["John Doe"], description="Display name")
    password: str = Field(..., min_length=6, max_length=128, description="Account password (min 6 chars)")


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr = Field(..., examples=["user@example.com"])
    password: str = Field(..., min_length=1)


class UserOut(BaseModel):
    """Schema for user response (excludes password)."""
    model_config = ConfigDict(from_attributes=True, json_schema_extra={
        "example": {
            "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
            "email": "user@example.com",
            "name": "John Doe",
            "created_at": "2026-01-15T10:30:00Z",
        }
    })

    id: UUID
    email: str
    name: str
    created_at: datetime


class Token(BaseModel):
    """JWT token response."""
    access_token: str = Field(..., description="JWT bearer token")
    token_type: str = Field(default="bearer", description="Token type (always 'bearer')")


class TokenData(BaseModel):
    """Data extracted from JWT token."""
    user_id: Optional[UUID] = None
