"""Order routes for CRUD operations."""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.order import (
    OrderCreate,
    OrderUpdate,
    OrderPartialUpdate,
    OrderStatusUpdate,
    OrderOut,
    OrderListOut,
)
from app.services import order_service

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new order."""
    return order_service.create_order(db, current_user, order_data)


@router.get("", response_model=List[OrderListOut])
def list_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all orders for the current user."""
    return order_service.get_user_orders(db, current_user)


@router.get("/{order_id}", response_model=OrderOut)
def get_order(
    order_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific order by ID."""
    return order_service.get_order_by_id(db, order_id, current_user)


@router.put("/{order_id}", response_model=OrderOut)
def update_order(
    order_id: UUID,
    update_data: OrderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Full update of an order."""
    return order_service.update_order(db, order_id, current_user, update_data)


@router.patch("/{order_id}", response_model=OrderOut)
def partial_update_order(
    order_id: UUID,
    update_data: OrderPartialUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Partial update of an order (shipping address or quantities)."""
    return order_service.partial_update_order(db, order_id, current_user, update_data)


@router.patch("/{order_id}/status", response_model=OrderOut)
def update_order_status(
    order_id: UUID,
    status_update: OrderStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update order status."""
    return order_service.update_order_status(db, order_id, current_user, status_update)


@router.delete("/{order_id}", response_model=OrderOut)
def cancel_order(
    order_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Cancel an order."""
    return order_service.cancel_order(db, order_id, current_user)
