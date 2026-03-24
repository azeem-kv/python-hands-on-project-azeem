"""Product service for business logic."""
from typing import Optional, List
from uuid import UUID
from sqlalchemy.orm import Session
from app.models.product import Product
from app.schemas.product import ProductOut


def get_all_products(db: Session, skip: int = 0, limit: int = 100) -> List[ProductOut]:
    """Get all products with pagination."""
    products = db.query(Product).offset(skip).limit(limit).all()
    return [ProductOut.model_validate(p) for p in products]


def get_product_by_id(db: Session, product_id: UUID) -> Optional[Product]:
    """Get a product by ID."""
    return db.query(Product).filter(Product.id == product_id).first()


def get_products_by_ids(db: Session, product_ids: List[UUID]) -> List[Product]:
    """Get multiple products by their IDs."""
    return db.query(Product).filter(Product.id.in_(product_ids)).all()


def get_products_by_category(db: Session, category: str) -> List[ProductOut]:
    """Get products by category."""
    products = db.query(Product).filter(Product.category == category).all()
    return [ProductOut.model_validate(p) for p in products]
