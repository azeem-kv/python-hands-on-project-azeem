"""Product schemas for request/response validation."""
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID
from datetime import datetime


class ProductBase(BaseModel):
    """Base product schema with common fields."""
    name: str = Field(..., min_length=1, max_length=200, description="Product name")
    description: Optional[str] = Field(None, max_length=2000, description="Product description")
    price: float = Field(..., gt=0, description="Price in USD (must be > 0)")
    stock: int = Field(0, ge=0, description="Available stock quantity")
    category: Optional[str] = Field(None, max_length=100, description="Product category")


class ProductCreate(ProductBase):
    """Schema for creating a product."""
    pass


class ProductOut(ProductBase):
    """Schema for product response."""
    model_config = ConfigDict(from_attributes=True, json_schema_extra={
        "example": {
            "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
            "name": "Wireless Mouse",
            "description": "Ergonomic wireless mouse with USB receiver",
            "price": 29.99,
            "stock": 150,
            "category": "Electronics",
            "created_at": "2026-01-15T10:30:00Z",
            "updated_at": "2026-01-15T10:30:00Z",
        }
    })

    id: UUID
    created_at: datetime
    updated_at: datetime
