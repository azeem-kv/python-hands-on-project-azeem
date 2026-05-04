"""Test configuration and fixtures."""
import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database.database import Base, get_db
from app.models import User, Product, Order, OrderItem
from app.core.security import hash_password, create_access_token

SQLALCHEMY_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql://oms_user:oms_password@localhost:5432/oms_test"
)

_engine = None
_TestingSessionLocal = None


def _get_engine():
    global _engine, _TestingSessionLocal
    if _engine is None:
        _engine = create_engine(SQLALCHEMY_DATABASE_URL)
        _TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)
    return _engine


def _get_session_factory():
    _get_engine()
    return _TestingSessionLocal


@pytest.fixture(scope="session", autouse=True)
def setup_database(request):
    """Create tables once at the start of the test session.
    Skips DB setup when only running unit tests (no DB needed).
    """
    items = [item for item in request.session.items if "unit" not in str(item.fspath)]
    if not items:
        yield
        return

    engine = _get_engine()
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def db_session():
    """Create a database session and truncate tables after each test."""
    session = _get_session_factory()()

    yield session

    session.rollback()
    session.close()

    engine = _get_engine()
    with engine.connect() as conn:
        conn.execute(text("TRUNCATE TABLE order_items, orders, products, users RESTART IDENTITY CASCADE"))
        conn.commit()


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with database override."""
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db_session):
    """Create a test user."""
    user = User(
        email="test@example.com",
        name="Test User",
        password_hash=hash_password("testpassword123")
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_user_token(test_user):
    """Create a JWT token for the test user."""
    return create_access_token(data={"sub": str(test_user.id)})


@pytest.fixture
def auth_headers(test_user_token):
    """Create authorization headers with JWT token."""
    return {"Authorization": f"Bearer {test_user_token}"}


@pytest.fixture
def test_products(db_session):
    """Create test products."""
    products = [
        Product(
            name="Test Product 1",
            description="Description 1",
            price=29.99,
            stock=100,
            category="Electronics"
        ),
        Product(
            name="Test Product 2",
            description="Description 2",
            price=49.99,
            stock=50,
            category="Electronics"
        ),
        Product(
            name="Test Product 3",
            description="Description 3",
            price=19.99,
            stock=5,
            category="Books"
        ),
    ]
    for product in products:
        db_session.add(product)
    db_session.commit()

    for product in products:
        db_session.refresh(product)

    return products
