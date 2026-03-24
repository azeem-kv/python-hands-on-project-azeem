"""Tests for product endpoints."""
import pytest


def test_list_products(client, test_products):
    """Test listing all products."""
    response = client.get("/api/v1/products")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3


def test_list_products_empty(client):
    """Test listing products when none exist."""
    response = client.get("/api/v1/products")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 0


def test_list_products_by_category(client, test_products):
    """Test filtering products by category."""
    response = client.get("/api/v1/products?category=Electronics")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    for product in data:
        assert product["category"] == "Electronics"


def test_get_product_by_id(client, test_products):
    """Test getting a specific product."""
    product = test_products[0]
    response = client.get(f"/api/v1/products/{product.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == product.name
    assert data["price"] == product.price


def test_get_product_not_found(client):
    """Test getting non-existent product."""
    response = client.get("/api/v1/products/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404


def test_products_pagination(client, test_products):
    """Test product pagination."""
    response = client.get("/api/v1/products?skip=1&limit=2")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
