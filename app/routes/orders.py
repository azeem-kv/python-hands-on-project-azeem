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


@router.post(
    "",
    response_model=OrderOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new order",
    description="Place a new order for the authenticated user. "
    "Validates product existence, stock availability, and deducts stock. "
    "Returns 400 if a product is not found or stock is insufficient.",
)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return order_service.create_order(db, current_user, order_data)


@router.get(
    "",
    response_model=List[OrderListOut],
    summary="List your orders",
    description="Returns all orders belonging to the authenticated user, "
    "sorted by most recent first. Items are excluded for performance.",
)
def list_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return order_service.get_user_orders(db, current_user)


@router.get(
    "/{order_id}",
    response_model=OrderOut,
    summary="Get order details",
    description="Returns full order details including line items. "
    "Returns 404 if order doesn't exist, 403 if it belongs to another user.",
)
def get_order(
    order_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return order_service.get_order_by_id(db, order_id, current_user)


@router.put(
    "/{order_id}",
    response_model=OrderOut,
    summary="Full order update",
    description="Replace the order's shipping address and/or items entirely. "
    "Only allowed for orders in 'pending' or 'confirmed' status.",
)
def update_order(
    order_id: UUID,
    update_data: OrderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return order_service.update_order(db, order_id, current_user, update_data)


@router.patch(
    "/{order_id}",
    response_model=OrderOut,
    summary="Partial order update",
    description="Update shipping address or adjust item quantities without replacing the entire order. "
    "Only allowed for orders in 'pending' or 'confirmed' status.",
)
def partial_update_order(
    order_id: UUID,
    update_data: OrderPartialUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return order_service.partial_update_order(db, order_id, current_user, update_data)


@router.patch(
    "/{order_id}/status",
    response_model=OrderOut,
    summary="Update order status",
    description="Transition the order to a new status. Valid transitions: "
    "pending->confirmed, confirmed->shipped, shipped->delivered, "
    "pending/confirmed->cancelled. Returns 400 for invalid transitions.",
)
def update_order_status(
    order_id: UUID,
    status_update: OrderStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return order_service.update_order_status(db, order_id, current_user, status_update)


@router.delete(
    "/{order_id}",
    response_model=OrderOut,
    summary="Cancel an order",
    description="Cancel an order and restore product stock. "
    "Only orders in 'pending' or 'confirmed' status can be cancelled.",
)
def cancel_order(
    order_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return order_service.cancel_order(db, order_id, current_user)
