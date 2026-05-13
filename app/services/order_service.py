"""Order service for business logic."""
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.order import Order, OrderItem, OrderStatus
from app.models.user import User
from app.schemas.order import (
    OrderCreate,
    OrderUpdate,
    OrderPartialUpdate,
    OrderStatusUpdate,
    OrderOut,
    OrderListOut,
)
from app.services import product_service
from app.core.logging_config import get_logger

logger = get_logger("order_service")


def create_order(db: Session, user: User, order_data: OrderCreate) -> OrderOut:
    """Create a new order."""
    product_ids = [item.product_id for item in order_data.items]
    products = product_service.get_products_by_ids(db, product_ids)
    products_map = {p.id: p for p in products}
    
    if len(products) != len(product_ids):
        missing = set(product_ids) - set(products_map.keys())
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Products not found: {[str(pid) for pid in missing]}"
        )
    
    for item in order_data.items:
        product = products_map[item.product_id]
        if product.stock < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock for product '{product.name}'. Available: {product.stock}"
            )
    
    order = Order(
        user_id=user.id,
        shipping_address=order_data.shipping_address,
        status=OrderStatus.PENDING
    )
    db.add(order)
    db.flush()
    
    total_amount = 0.0
    order_items = []
    
    for item_data in order_data.items:
        product = products_map[item_data.product_id]
        subtotal = product.price * item_data.quantity
        total_amount += subtotal
        
        order_item = OrderItem(
            order_id=order.id,
            product_id=item_data.product_id,
            quantity=item_data.quantity,
            unit_price=product.price,
            subtotal=subtotal
        )
        order_items.append(order_item)
        
        product.stock -= item_data.quantity
    
    order.total_amount = total_amount
    db.add_all(order_items)
    db.commit()
    db.refresh(order)

    logger.info("Order created: id=%s user=%s total=%.2f", order.id, user.id, total_amount)
    return OrderOut.model_validate(order)


def get_user_orders(db: Session, user: User) -> list[OrderListOut]:
    """Get all orders for a user."""
    orders = db.query(Order).filter(Order.user_id == user.id).order_by(Order.created_at.desc()).all()
    return [OrderListOut.model_validate(o) for o in orders]


def get_order_by_id(db: Session, order_id: UUID, user: User) -> OrderOut:
    """Get a specific order by ID."""
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if order.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this order"
        )
    
    return OrderOut.model_validate(order)


def update_order(db: Session, order_id: UUID, user: User, update_data: OrderUpdate) -> OrderOut:
    """Full update of an order (PUT)."""
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if order.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this order"
        )
    
    if order.status not in [OrderStatus.PENDING, OrderStatus.CONFIRMED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot update order with status '{order.status.value}'"
        )
    
    if update_data.shipping_address:
        order.shipping_address = update_data.shipping_address
    
    if update_data.items:
        _restore_stock(db, order)
        
        for item in order.items:
            db.delete(item)
        
        product_ids = [item.product_id for item in update_data.items]
        products = product_service.get_products_by_ids(db, product_ids)
        products_map = {p.id: p for p in products}
        
        if len(products) != len(product_ids):
            missing = set(product_ids) - set(products_map.keys())
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Products not found: {[str(pid) for pid in missing]}"
            )
        
        for item in update_data.items:
            product = products_map[item.product_id]
            if product.stock < item.quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Insufficient stock for product '{product.name}'"
                )
        
        total_amount = 0.0
        for item_data in update_data.items:
            product = products_map[item_data.product_id]
            subtotal = product.price * item_data.quantity
            total_amount += subtotal
            
            order_item = OrderItem(
                order_id=order.id,
                product_id=item_data.product_id,
                quantity=item_data.quantity,
                unit_price=product.price,
                subtotal=subtotal
            )
            db.add(order_item)
            product.stock -= item_data.quantity
        
        order.total_amount = total_amount
    
    db.commit()
    db.refresh(order)
    
    return OrderOut.model_validate(order)


def partial_update_order(db: Session, order_id: UUID, user: User, update_data: OrderPartialUpdate) -> OrderOut:
    """Partial update of an order (PATCH)."""
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if order.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this order"
        )
    
    if order.status not in [OrderStatus.PENDING, OrderStatus.CONFIRMED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot update order with status '{order.status.value}'"
        )
    
    if update_data.shipping_address:
        order.shipping_address = update_data.shipping_address
    
    if update_data.quantity_updates:
        total_amount = 0.0
        items_map = {str(item.product_id): item for item in order.items}
        
        for product_id_str, new_quantity in update_data.quantity_updates.items():
            if new_quantity <= 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Quantity must be greater than 0"
                )
            
            if product_id_str not in items_map:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Product {product_id_str} not in this order"
                )
            
            item = items_map[product_id_str]
            product = product_service.get_product_by_id(db, item.product_id)
            
            quantity_diff = new_quantity - item.quantity
            if quantity_diff > 0 and product.stock < quantity_diff:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Insufficient stock for product '{product.name}'"
                )
            
            product.stock -= quantity_diff
            item.quantity = new_quantity
            item.subtotal = item.unit_price * new_quantity
        
        for item in order.items:
            total_amount += item.subtotal
        
        order.total_amount = total_amount
    
    db.commit()
    db.refresh(order)
    
    return OrderOut.model_validate(order)


def update_order_status(db: Session, order_id: UUID, user: User, status_update: OrderStatusUpdate) -> OrderOut:
    """Update order status."""
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if order.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this order"
        )
    
    valid_transitions = {
        OrderStatus.PENDING: [OrderStatus.CONFIRMED, OrderStatus.CANCELLED],
        OrderStatus.CONFIRMED: [OrderStatus.SHIPPED, OrderStatus.CANCELLED],
        OrderStatus.SHIPPED: [OrderStatus.DELIVERED],
        OrderStatus.DELIVERED: [],
        OrderStatus.CANCELLED: [],
    }
    
    if status_update.status not in valid_transitions.get(order.status, []):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot transition from '{order.status.value}' to '{status_update.status.value}'"
        )
    
    if status_update.status == OrderStatus.CANCELLED:
        _restore_stock(db, order)

    old_status = order.status.value
    order.status = status_update.status
    db.commit()
    db.refresh(order)

    logger.info("Order %s status: %s -> %s", order.id, old_status, status_update.status.value)
    return OrderOut.model_validate(order)


def cancel_order(db: Session, order_id: UUID, user: User) -> OrderOut:
    """Cancel an order."""
    return update_order_status(
        db, order_id, user,
        OrderStatusUpdate(status=OrderStatus.CANCELLED)
    )


def _restore_stock(db: Session, order: Order) -> None:
    """Restore product stock when order is cancelled or items are removed."""
    for item in order.items:
        product = product_service.get_product_by_id(db, item.product_id)
        if product:
            product.stock += item.quantity
