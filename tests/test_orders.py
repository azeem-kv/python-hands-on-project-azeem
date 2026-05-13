"""Tests for order endpoints."""
import pytest
from app.models.order import OrderStatus


def test_create_order(client, test_user, auth_headers, test_products):
    """Test creating a new order."""
    response = client.post(
        "/api/v1/orders",
        headers=auth_headers,
        json={
            "shipping_address": "123 Test Street, Test City",
            "items": [
                {"product_id": str(test_products[0].id), "quantity": 2},
                {"product_id": str(test_products[1].id), "quantity": 1}
            ]
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["shipping_address"] == "123 Test Street, Test City"
    assert data["status"] == "pending"
    assert len(data["items"]) == 2
    expected_total = (test_products[0].price * 2) + (test_products[1].price * 1)
    assert abs(data["total_amount"] - expected_total) < 0.01


def test_create_order_unauthenticated(client, test_products):
    """Test creating order without authentication fails."""
    response = client.post(
        "/api/v1/orders",
        json={
            "shipping_address": "123 Test Street",
            "items": [{"product_id": str(test_products[0].id), "quantity": 1}]
        }
    )
    assert response.status_code == 403


def test_create_order_invalid_product(client, auth_headers):
    """Test creating order with non-existent product."""
    response = client.post(
        "/api/v1/orders",
        headers=auth_headers,
        json={
            "shipping_address": "123 Test Street",
            "items": [
                {"product_id": "00000000-0000-0000-0000-000000000000", "quantity": 1}
            ]
        }
    )
    assert response.status_code == 400
    assert "not found" in response.json()["message"].lower()


def test_create_order_insufficient_stock(client, auth_headers, test_products):
    """Test creating order with insufficient stock."""
    response = client.post(
        "/api/v1/orders",
        headers=auth_headers,
        json={
            "shipping_address": "123 Test Street",
            "items": [
                {"product_id": str(test_products[2].id), "quantity": 100}
            ]
        }
    )
    assert response.status_code == 400
    assert "insufficient stock" in response.json()["message"].lower()


def test_create_order_empty_items(client, auth_headers):
    """Test creating order with no items fails."""
    response = client.post(
        "/api/v1/orders",
        headers=auth_headers,
        json={
            "shipping_address": "123 Test Street",
            "items": []
        }
    )
    assert response.status_code == 422


def test_create_order_invalid_quantity(client, auth_headers, test_products):
    """Test creating order with zero quantity fails."""
    response = client.post(
        "/api/v1/orders",
        headers=auth_headers,
        json={
            "shipping_address": "123 Test Street",
            "items": [
                {"product_id": str(test_products[0].id), "quantity": 0}
            ]
        }
    )
    assert response.status_code == 422


def test_list_user_orders(client, test_user, auth_headers, test_products):
    """Test listing user's orders."""
    client.post(
        "/api/v1/orders",
        headers=auth_headers,
        json={
            "shipping_address": "Address 1",
            "items": [{"product_id": str(test_products[0].id), "quantity": 1}]
        }
    )
    client.post(
        "/api/v1/orders",
        headers=auth_headers,
        json={
            "shipping_address": "Address 2",
            "items": [{"product_id": str(test_products[1].id), "quantity": 1}]
        }
    )
    
    response = client.get("/api/v1/orders", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_get_order_by_id(client, auth_headers, test_products):
    """Test getting a specific order."""
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers,
        json={
            "shipping_address": "123 Test Street",
            "items": [{"product_id": str(test_products[0].id), "quantity": 1}]
        }
    )
    order_id = create_response.json()["id"]
    
    response = client.get(f"/api/v1/orders/{order_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["id"] == order_id


def test_get_order_forbidden(client, auth_headers, test_products, db_session):
    """Test accessing another user's order fails."""
    from app.models.user import User
    from app.core.security import hash_password, create_access_token
    
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers,
        json={
            "shipping_address": "123 Test Street",
            "items": [{"product_id": str(test_products[0].id), "quantity": 1}]
        }
    )
    order_id = create_response.json()["id"]
    
    other_user = User(
        email="other@example.com",
        name="Other User",
        password_hash=hash_password("password123")
    )
    db_session.add(other_user)
    db_session.commit()
    db_session.refresh(other_user)
    
    other_token = create_access_token(data={"sub": str(other_user.id)})
    other_headers = {"Authorization": f"Bearer {other_token}"}
    
    response = client.get(f"/api/v1/orders/{order_id}", headers=other_headers)
    assert response.status_code == 403


def test_partial_update_order_address(client, auth_headers, test_products):
    """Test partial update of order shipping address."""
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers,
        json={
            "shipping_address": "Old Address",
            "items": [{"product_id": str(test_products[0].id), "quantity": 1}]
        }
    )
    order_id = create_response.json()["id"]
    
    response = client.patch(
        f"/api/v1/orders/{order_id}",
        headers=auth_headers,
        json={"shipping_address": "New Address"}
    )
    assert response.status_code == 200
    assert response.json()["shipping_address"] == "New Address"


def test_partial_update_order_quantity(client, auth_headers, test_products):
    """Test partial update of order item quantity."""
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers,
        json={
            "shipping_address": "123 Test Street",
            "items": [{"product_id": str(test_products[0].id), "quantity": 1}]
        }
    )
    order_id = create_response.json()["id"]
    product_id = str(test_products[0].id)
    
    response = client.patch(
        f"/api/v1/orders/{order_id}",
        headers=auth_headers,
        json={"quantity_updates": {product_id: 3}}
    )
    assert response.status_code == 200
    assert response.json()["items"][0]["quantity"] == 3


def test_update_order_status(client, auth_headers, test_products):
    """Test updating order status."""
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers,
        json={
            "shipping_address": "123 Test Street",
            "items": [{"product_id": str(test_products[0].id), "quantity": 1}]
        }
    )
    order_id = create_response.json()["id"]
    
    response = client.patch(
        f"/api/v1/orders/{order_id}/status",
        headers=auth_headers,
        json={"status": "confirmed"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "confirmed"


def test_update_order_status_invalid_transition(client, auth_headers, test_products):
    """Test invalid status transition fails."""
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers,
        json={
            "shipping_address": "123 Test Street",
            "items": [{"product_id": str(test_products[0].id), "quantity": 1}]
        }
    )
    order_id = create_response.json()["id"]
    
    response = client.patch(
        f"/api/v1/orders/{order_id}/status",
        headers=auth_headers,
        json={"status": "delivered"}
    )
    assert response.status_code == 400


def test_cancel_order(client, auth_headers, test_products):
    """Test cancelling an order."""
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers,
        json={
            "shipping_address": "123 Test Street",
            "items": [{"product_id": str(test_products[0].id), "quantity": 1}]
        }
    )
    order_id = create_response.json()["id"]
    
    response = client.delete(f"/api/v1/orders/{order_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


def test_cancel_order_restores_stock(client, auth_headers, test_products, db_session):
    """Test cancelling order restores product stock."""
    from app.models.product import Product
    
    initial_stock = test_products[0].stock
    quantity_ordered = 5
    
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers,
        json={
            "shipping_address": "123 Test Street",
            "items": [{"product_id": str(test_products[0].id), "quantity": quantity_ordered}]
        }
    )
    order_id = create_response.json()["id"]
    
    db_session.expire_all()
    product = db_session.query(Product).filter(Product.id == test_products[0].id).first()
    assert product.stock == initial_stock - quantity_ordered
    
    client.delete(f"/api/v1/orders/{order_id}", headers=auth_headers)
    
    db_session.expire_all()
    product = db_session.query(Product).filter(Product.id == test_products[0].id).first()
    assert product.stock == initial_stock
