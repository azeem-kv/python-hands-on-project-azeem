"""End-to-end integration tests: full auth -> order lifecycle on test DB."""
import pytest


def test_full_register_login_order_flow(client, test_products):
    """Register a new user, login, create an order, then verify it — full lifecycle."""

    # 1. Register
    register_resp = client.post(
        "/api/v1/auth/register",
        json={"email": "flow@example.com", "name": "Flow User", "password": "flowpass123"},
    )
    assert register_resp.status_code == 201
    user_data = register_resp.json()
    assert user_data["email"] == "flow@example.com"

    # 2. Login
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "flow@example.com", "password": "flowpass123"},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Verify /me
    me_resp = client.get("/api/v1/auth/me", headers=headers)
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "flow@example.com"

    # 4. Browse products
    products_resp = client.get("/api/v1/products")
    assert products_resp.status_code == 200
    products = products_resp.json()
    assert len(products) >= 2

    # 5. Create order
    order_resp = client.post(
        "/api/v1/orders",
        headers=headers,
        json={
            "shipping_address": "456 Integration Blvd",
            "items": [
                {"product_id": str(test_products[0].id), "quantity": 1},
                {"product_id": str(test_products[1].id), "quantity": 2},
            ],
        },
    )
    assert order_resp.status_code == 201
    order = order_resp.json()
    order_id = order["id"]
    assert order["status"] == "pending"
    assert len(order["items"]) == 2

    # 6. List orders shows our new order
    list_resp = client.get("/api/v1/orders", headers=headers)
    assert list_resp.status_code == 200
    assert any(o["id"] == order_id for o in list_resp.json())

    # 7. Get order by id
    detail_resp = client.get(f"/api/v1/orders/{order_id}", headers=headers)
    assert detail_resp.status_code == 200
    assert detail_resp.json()["shipping_address"] == "456 Integration Blvd"

    # 8. Update status pending -> confirmed
    status_resp = client.patch(
        f"/api/v1/orders/{order_id}/status",
        headers=headers,
        json={"status": "confirmed"},
    )
    assert status_resp.status_code == 200
    assert status_resp.json()["status"] == "confirmed"

    # 9. Cancel order (confirmed -> cancelled)
    cancel_resp = client.delete(f"/api/v1/orders/{order_id}", headers=headers)
    assert cancel_resp.status_code == 200
    assert cancel_resp.json()["status"] == "cancelled"

    # 10. Verify the order shows cancelled
    final_resp = client.get(f"/api/v1/orders/{order_id}", headers=headers)
    assert final_resp.status_code == 200
    assert final_resp.json()["status"] == "cancelled"


def test_error_consistency_across_endpoints(client):
    """Verify all error responses follow the same consistent structure."""

    # Validation error (422) — missing required fields
    resp = client.post("/api/v1/auth/register", json={})
    assert resp.status_code == 422
    body = resp.json()
    assert body["error"] is True
    assert body["status_code"] == 422
    assert "details" in body

    # Not found (404)
    resp = client.get("/api/v1/products/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404
    body = resp.json()
    assert body["error"] is True
    assert body["status_code"] == 404

    # Auth required (403)
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 403
    body = resp.json()
    assert body["error"] is True
