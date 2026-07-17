# Product Inventory Manager — REST API

A REST API for managing product inventory, built with **FastAPI**, **Pydantic**, and **MongoDB**.
Supports full CRUD on products, JWT-based authentication, and request validation.

## Features

- Full CRUD REST endpoints for products (create, list, search/filter, update, delete)
- Request/response validation with Pydantic models
- JWT authentication — endpoints are protected and require a valid bearer token
- Password hashing with bcrypt
- Duplicate SKU prevention and structured error handling
- Persistent storage with MongoDB (via Motor, the async MongoDB driver)
- Automated tests with pytest (in-memory MongoDB mock, no real DB required to run tests)

## Tech Stack

Python, FastAPI, Pydantic, Motor (MongoDB), python-jose (JWT), passlib (bcrypt), pytest

## Getting Started

### 1. Clone and install dependencies

```bash
git clone https://github.com/<your-username>/product-inventory-manager.git
cd product-inventory-manager
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
# edit .env if needed
```

### 3. Run MongoDB

Easiest option — with Docker:

```bash
docker compose up -d mongo
```

Or point `MONGO_URI` in `.env` at any MongoDB instance (e.g. MongoDB Atlas).

### 4. Run the API

```bash
uvicorn app.main:app --reload
```

The API will be live at `http://localhost:8000`.
Interactive docs (Swagger UI): `http://localhost:8000/docs`

### 5. Run the whole stack with Docker Compose

```bash
docker compose up --build
```

## Running Tests

Tests run against an in-memory MongoDB mock, so no database setup is required:

```bash
pytest
```

## API Overview

| Method | Endpoint            | Auth required | Description                  |
|--------|----------------------|:---:|-------------------------------|
| POST   | `/auth/register`     | ❌ | Create a new user account     |
| POST   | `/auth/login`        | ❌ | Log in, returns a JWT token   |
| POST   | `/products/`          | ✅ | Create a new product          |
| GET    | `/products/`          | ✅ | List products (filter by `category`, search by `search`) |
| GET    | `/products/{id}`      | ✅ | Get a single product          |
| PUT    | `/products/{id}`      | ✅ | Update a product              |
| DELETE | `/products/{id}`      | ✅ | Delete a product              |

Pass the JWT from `/auth/login` as `Authorization: Bearer <token>` on protected routes.

## Project Structure

```
app/
├── main.py           # FastAPI app + router registration
├── config.py         # Environment-based settings
├── database.py       # MongoDB connection (Motor)
├── models.py          # Pydantic request/response schemas
├── security.py        # Password hashing + JWT helpers
├── auth.py            # get_current_user dependency
└── routers/
    ├── auth.py         # /auth endpoints
    └── products.py      # /products CRUD endpoints
tests/                  # pytest suite (mongomock-based)
```

## License

MIT
