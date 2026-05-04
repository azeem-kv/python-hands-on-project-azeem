"""Product routes for listing products."""
from typing import Optional, List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.schemas.product import ProductOut
from app.services import product_service

router = APIRouter(prefix="/products", tags=["Products"])


@router.get(
    "",
    response_model=List[ProductOut],
    summary="List products",
    description="Returns a paginated list of products. "
    "Optionally filter by category. Supports skip/limit pagination.",
)
def list_products(
    skip: int = Query(0, ge=0, description="Number of products to skip"),
    limit: int = Query(100, ge=1, le=100, description="Max products to return (1-100)"),
    category: Optional[str] = Query(None, description="Filter by category name"),
    db: Session = Depends(get_db),
):
    if category:
        return product_service.get_products_by_category(db, category)
    return product_service.get_all_products(db, skip=skip, limit=limit)


@router.get(
    "/{product_id}",
    response_model=ProductOut,
    summary="Get product by ID",
    description="Returns a single product by its UUID. Returns 404 if not found.",
)
def get_product(product_id: UUID, db: Session = Depends(get_db)):
    product = product_service.get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return ProductOut.model_validate(product)
