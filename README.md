# Order Management System (OMS) - Backend API

A simple Order Management System backend built with **Python + FastAPI** for learning backend fundamentals.

## Features

- **User Authentication**: JWT-based registration and login
- **Product Catalog**: Browse and filter products
- **Order Management**: Create, view, update, and cancel orders
- **Stock Management**: Automatic stock deduction and restoration
- **Order Status Workflow**: Pending → Confirmed → Shipped → Delivered

## Tech Stack

- **Framework**: FastAPI (Python 3.9+)
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy 2.0
- **Migrations**: Alembic
- **Authentication**: JWT (python-jose) + Argon2 password hashing
- **Validation**: Pydantic v2
- **Testing**: pytest
- **Containerization**: Docker + Docker Compose

## Project Structure

```
.
├── app/
│   ├── core/              # Configuration, security, dependencies
│   │   ├── config.py      # Environment settings
│   │   ├── security.py    # Password hashing, JWT
│   │   └── dependencies.py # FastAPI dependencies
│   ├── database/
│   │   └── database.py    # Database connection & session
│   ├── models/            # SQLAlchemy ORM models
│   │   ├── user.py        # User model
│   │   ├── product.py     # Product model
│   │   └── order.py       # Order & OrderItem models
│   ├── schemas/           # Pydantic request/response schemas
│   │   ├── user.py        # Auth schemas
│   │   ├── product.py     # Product schemas
│   │   └── order.py       # Order schemas
│   ├── routes/            # API endpoints (controllers)
│   │   ├── auth.py        # Authentication routes
│   │   ├── products.py    # Product routes
│   │   ├── orders.py      # Order routes
│   │   └── health.py      # Health check
│   ├── services/          # Business logic layer
│   │   ├── user_service.py
│   │   ├── product_service.py
│   │   └── order_service.py
│   └── main.py            # Application entry point
├── alembic/               # Database migrations
│   ├── versions/          # Migration files
│   └── env.py             # Migration config
├── scripts/
│   └── seed_products.py   # Seed initial products
├── tests/                 # Test files
├── docker-compose.yml     # Docker services
├── Dockerfile             # Application container
├── requirements.txt       # Python dependencies
└── .env.example           # Environment template
```

## Quick Start

### Option 1: Docker (Recommended)

```bash
# Start all services (API + PostgreSQL)
docker-compose up --build

# API will be available at http://localhost:8000
# Swagger docs at http://localhost:8000/docs
```

### Option 2: Local Development

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment
cp .env.example .env
# Edit .env with your database credentials

# 4. Start PostgreSQL (via Docker or local install)
docker run -d --name oms_postgres \
  -e POSTGRES_USER=user \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=db \
  -p 5432:5432 \
  postgres:15-alpine

# 5. Run migrations
alembic upgrade head

# 6. Seed products (optional)
python scripts/seed_products.py

# 7. Run the application
uvicorn app.main:app --reload

# API will be available at http://localhost:8000
```

## Running Tests

```bash
# With virtual environment activated
pytest

# With coverage
pytest --cov=app

# Verbose output
pytest -v
```

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login and get JWT |
| GET | `/api/v1/auth/me` | Get current user profile |

### Products
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/products` | List all products |
| GET | `/api/v1/products?category=Electronics` | Filter by category |
| GET | `/api/v1/products/{id}` | Get product by ID |

### Orders (Protected - requires JWT)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/orders` | Create new order |
| GET | `/api/v1/orders` | List user's orders |
| GET | `/api/v1/orders/{id}` | Get order details |
| PUT | `/api/v1/orders/{id}` | Full order update |
| PATCH | `/api/v1/orders/{id}` | Partial update (address/qty) |
| PATCH | `/api/v1/orders/{id}/status` | Update order status |
| DELETE | `/api/v1/orders/{id}` | Cancel order |

### Health
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/docs` | Swagger UI |
| GET | `/redoc` | ReDoc documentation |

## Example API Usage

### Register a User
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "name": "John Doe", "password": "secretpass123"}'
```

### Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "secretpass123"}'
```

### Create Order (with JWT)
```bash
curl -X POST http://localhost:8000/api/v1/orders \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "shipping_address": "123 Main St, City, Country",
    "items": [
      {"product_id": "product-uuid-here", "quantity": 2}
    ]
  }'
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection | `postgresql://oms_user:oms_password@db:5432/oms_db` |
| `JWT_SECRET_KEY` | Secret for JWT tokens | (required) |
| `JWT_ALGORITHM` | JWT signing algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration | `30` |
| `DEBUG` | Enable debug mode | `false` |

## Database Schema

```
┌──────────────┐       ┌──────────────┐
│    users     │       │   products   │
├──────────────┤       ├──────────────┤
│ id (UUID)    │       │ id (UUID)    │
│ email        │       │ name         │
│ name         │       │ description  │
│ password_hash│       │ price        │
│ created_at   │       │ stock        │
│ updated_at   │       │ category     │
└──────────────┘       │ created_at   │
       │               │ updated_at   │
       │               └──────────────┘
       │                      │
       ▼                      │
┌──────────────┐              │
│    orders    │              │
├──────────────┤              │
│ id (UUID)    │              │
│ user_id (FK) │              │
│ status       │              │
│ total_amount │              │
│ shipping_addr│              │
│ created_at   │              │
│ updated_at   │              │
└──────────────┘              │
       │                      │
       ▼                      ▼
┌────────────────────────────────┐
│         order_items            │
├────────────────────────────────┤
│ id (UUID)                      │
│ order_id (FK)                  │
│ product_id (FK)                │
│ quantity                       │
│ unit_price                     │
│ subtotal                       │
│ created_at                     │
└────────────────────────────────┘
```

## Order Status Flow

```
PENDING → CONFIRMED → SHIPPED → DELIVERED
    ↓         ↓
 CANCELLED  CANCELLED
```

## Error Response Format

All errors follow a consistent JSON structure:

```json
{
  "error": true,
  "status_code": 422,
  "message": "Validation error: invalid request data",
  "details": [
    {"field": "body -> email", "message": "value is not a valid email address"}
  ]
}
```

| Status | Meaning |
|--------|---------|
| 400 | Bad request (business rule violation) |
| 401 | Invalid or missing authentication |
| 403 | Forbidden (accessing another user's resource) |
| 404 | Resource not found |
| 422 | Validation error (invalid input shape/type) |
| 500 | Unexpected server error |

## Logging

The application uses structured logging via Python's `logging` module:

- **Request logs**: every incoming request and outgoing response with method, path, status, and duration
- **Error logs**: all HTTP errors and unhandled exceptions with stack traces
- **App logs**: startup and key lifecycle events

Log level is controlled by the `DEBUG` environment variable (`true` = DEBUG, `false` = INFO).

```bash
# View logs in Docker
docker-compose logs -f app

# Sample log output
2026-01-15 10:30:00 | INFO     | oms.requests | -> POST /api/v1/auth/register
2026-01-15 10:30:01 | INFO     | oms.requests | <- POST /api/v1/auth/register 201 (45.2ms)
```

## Development

```bash
# Stop containers
docker-compose down

# Stop and remove volumes (reset database)
docker-compose down -v

# View logs
docker-compose logs -f app

# Rebuild after code changes
docker-compose up --build

# Run migrations
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "description"
```
