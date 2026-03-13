User Management Service

A production-ready FastAPI-based User Management System with JWT authentication, RBAC, organization management, API key authentication, audit logging, and Docker support.

Features

JWT Authentication (Access + Refresh Tokens)

Secure Refresh Token Rotation

Email Verification Flow

Role-Based Access Control (USER, MANAGER, ADMIN)

Organization Management with Capacity Limits

API Key Authentication with Scopes and Expiration

Audit Logging for Security Events

Rate Limiting (Login Endpoint)

Security Headers Middleware

PostgreSQL with SQLAlchemy 2.0 (Async)

Alembic Database Migrations

Docker & Docker Compose Support

Pytest Test Suite

Tech Stack

Python 3.11+

FastAPI

SQLAlchemy 2.0

PostgreSQL

Alembic

Uvicorn

Pytest

Docker

Project Structure
app/
├── main.py
├── config.py
├── database.py
├── models/
├── routers/
├── services/
├── dependencies.py

alembic/
tests/
Dockerfile
docker-compose.yml
requirements.txt
Local Setup
1. Clone Repository
git clone https://github.com/pmomk/user-management-service.git
cd user-management-service
2. Create Virtual Environment
python3 -m venv venv
source venv/bin/activate
3. Install Dependencies
pip install -r requirements.txt
4. Create .env File

Copy example:

cp .env.example .env

Or manually create:

DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/userdb
JWT_SECRET_KEY=supersecretkey
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
BCRYPT_ROUNDS=12
CORS_ORIGINS=["http://localhost:3000"]
RATE_LIMIT_LOGIN=5/minute
5. Run Migrations
alembic upgrade head
6. Start Application
uvicorn app.main:app --reload

Application URL:
http://127.0.0.1:8000

Swagger Documentation:
http://127.0.0.1:8000/docs

Docker Setup

Build and run all services:

docker compose up --build

Services:

db (PostgreSQL)

migrate (Alembic migrations)

api (FastAPI application)

Running Tests

Run tests:

pytest

Verbose mode:

pytest -v
Authentication Flow

Register
POST /api/v1/auth/register

Verify Email
POST /api/v1/auth/verify-email

Login
POST /api/v1/auth/login

Refresh Token
POST /api/v1/auth/refresh

Logout
POST /api/v1/auth/logout

Roles

USER

Manage own profile

MANAGER

Manage users within their organization

ADMIN

Full system access

Database Models

User

Organization

RefreshToken

APIKey

AuditLog

All models use:

UUID primary keys

Indexed fields

Foreign key constraints

Timezone-aware timestamps

Creating New Migrations

Create migration:

alembic revision --autogenerate -m "migration message"

Apply migration:

alembic upgrade head
Production Notes

Use a strong JWT_SECRET_KEY

Configure secure CORS origins

Use HTTPS in production

Use secure PostgreSQL credentials

Configure proper rate limits

Monitor audit logs