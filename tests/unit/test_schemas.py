"""Pure unit tests for Pydantic schema validation (no database required)."""
import pytest
from uuid import uuid4
from pydantic import ValidationError
from app.schemas.user import UserCreate, UserLogin
from app.schemas.order import OrderCreate, OrderItemCreate, OrderPartialUpdate


class TestUserSchemas:
    """Unit tests for user request schemas."""

    def test_valid_user_create(self):
        user = UserCreate(email="a@b.com", name="Alice", password="secret123")
        assert user.email == "a@b.com"

    def test_user_create_invalid_email(self):
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(email="not-an-email", name="Bob", password="pass")
        assert "email" in str(exc_info.value).lower()

    def test_user_login_requires_email_and_password(self):
        with pytest.raises(ValidationError):
            UserLogin(email="a@b.com")  # missing password

    def test_user_create_missing_name(self):
        with pytest.raises(ValidationError):
            UserCreate(email="a@b.com", password="pass123")


class TestOrderSchemas:
    """Unit tests for order request schemas."""

    def test_valid_order_create(self):
        order = OrderCreate(
            shipping_address="123 Main St",
            items=[OrderItemCreate(product_id=uuid4(), quantity=2)],
        )
        assert order.shipping_address == "123 Main St"
        assert len(order.items) == 1

    def test_order_create_empty_address_rejected(self):
        with pytest.raises(ValidationError) as exc_info:
            OrderCreate(
                shipping_address="   ",
                items=[OrderItemCreate(product_id=uuid4(), quantity=1)],
            )
        assert "shipping" in str(exc_info.value).lower() or "address" in str(exc_info.value).lower()

    def test_order_create_empty_items_rejected(self):
        with pytest.raises(ValidationError):
            OrderCreate(shipping_address="123 Main St", items=[])

    def test_order_item_zero_quantity_rejected(self):
        with pytest.raises(ValidationError):
            OrderItemCreate(product_id=uuid4(), quantity=0)

    def test_order_item_negative_quantity_rejected(self):
        with pytest.raises(ValidationError):
            OrderItemCreate(product_id=uuid4(), quantity=-5)

    def test_partial_update_allows_empty(self):
        update = OrderPartialUpdate()
        assert update.shipping_address is None
        assert update.quantity_updates is None
