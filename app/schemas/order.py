"""Order schemas for request/response validation."""
from typing import Optional, List, Dict
from pydantic import BaseModel, ConfigDict, field_validator
from uuid import UUID
from datetime import datetime
from app.models.order import OrderStatus


class OrderItemCreate(BaseModel):
    """Schema for creating an order item."""
    product_id: UUID
    quantity: int

    @field_validator("quantity")
    @classmethod
    def quantity_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError("Quantity must be greater than 0")
        return v


class OrderItemOut(BaseModel):
    """Schema for order item response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product_id: UUID
    quantity: int
    unit_price: float
    subtotal: float


class OrderCreate(BaseModel):
    """Schema for creating an order."""
    shipping_address: str
    items: List[OrderItemCreate]

    @field_validator("shipping_address")
    @classmethod
    def address_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("Shipping address cannot be empty")
        return v.strip()

    @field_validator("items")
    @classmethod
    def items_not_empty(cls, v):
        if not v:
            raise ValueError("Order must have at least one item")
        return v


class OrderUpdate(BaseModel):
    """Schema for full order update."""
    shipping_address: Optional[str] = None
    items: Optional[List[OrderItemCreate]] = None

    @field_validator("shipping_address")
    @classmethod
    def address_not_empty(cls, v):
        if v is not None and not v.strip():
            raise ValueError("Shipping address cannot be empty")
        return v.strip() if v else v


class OrderPartialUpdate(BaseModel):
    """Schema for partial order update (PATCH)."""
    shipping_address: Optional[str] = None
    quantity_updates: Optional[Dict[str, int]] = None

    @field_validator("shipping_address")
    @classmethod
    def address_not_empty(cls, v):
        if v is not None and not v.strip():
            raise ValueError("Shipping address cannot be empty")
        return v.strip() if v else v


class OrderStatusUpdate(BaseModel):
    """Schema for updating order status."""
    status: OrderStatus


class OrderOut(BaseModel):
    """Schema for order response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    status: OrderStatus
    total_amount: float
    shipping_address: str
    items: List[OrderItemOut]
    created_at: datetime
    updated_at: datetime


class OrderListOut(BaseModel):
    """Schema for order list response (without items for performance)."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: OrderStatus
    total_amount: float
    shipping_address: str
    created_at: datetime
