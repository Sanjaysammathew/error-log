# ErrorLog Management API

An asynchronous, role-based backend system for reporting, assigning, tracking, and resolving technical issues through a structured ticket workflow.

## 1. Project Abstract

ErrorLog Management is a REST API designed to centralise the process of reporting and handling technical issues within an organisation. Employees can create tickets, add remarks, and attach supporting images. Administrators can manage users, ticket assignments, and ticket progress.

The system maintains status history and remarks for traceability, supports overdue-ticket tracking, and sends email notifications for selected workflow events. JWT-based authentication and role-based authorisation protect the endpoints. The application is built with FastAPI, asynchronous SQLAlchemy, and PostgreSQL, following a layered architecture that separates API routes, schemas, services, repository interfaces, and database operations. Automated tests are included for API routes and service-layer logic.

## 2. Main Features

- JWT authentication with access tokens.
- Role-based access for **ADMIN** and **EMPLOYEE** users.
- User management.
- Ticket creation, assignment, retrieval, status updates, closure, and overdue-ticket listing.
- Ticket remarks and chronological status history.
- JPEG and PNG ticket-image uploads and deletion.
- Email notifications through the Mailjet API.
- Request logging, application logging, health check, and custom exception handling.

## 3. Technology Stack and Concepts

| Technology / Concept | Purpose |
|---|---|
| Python | Main backend programming language. |
| FastAPI | Builds asynchronous REST endpoints and provides dependency injection and OpenAPI documentation. |
| Pydantic | Validates request data and defines response schemas. |
| Pydantic Settings | Loads application configuration from environment variables and `.env`. |
| PostgreSQL | Stores application data in relational tables. |
| SQLAlchemy 2.x Async ORM | Maps Python classes to tables and performs asynchronous database operations using `AsyncSession`. |
| asyncpg | Asynchronous PostgreSQL driver. |
| Alembic | Tracks and applies database schema changes through migrations. |
| JWT (PyJWT) | Creates and verifies signed access tokens. |
| Argon2 (`pwdlib`) | Hashes passwords before storing them. |
| RBAC | Restricts operations according to the logged-in user's role. |
| Repository Pattern | Separates database access from business logic. |
| Repository Interfaces | Define contracts for repository implementations. |
| Service Layer | Holds business rules and coordinates repository operations. |
| Dependency Injection | Supplies database sessions and services to route handlers. |
| SQLAlchemy Relationships and Foreign Keys | Connect related records and maintain referential integrity. |
| Pytest / pytest-asyncio | Runs unit tests and API tests, including asynchronous test setup. |
| AsyncMock | Mocks asynchronous repository or service dependencies in unit tests. |
| Ruff | Checks Python code quality, imports, and formatting. |
| HTTPX | Makes asynchronous HTTP requests to the Mailjet API and supports HTTP testing dependencies. |
| aiofiles | Reads and writes uploaded image files asynchronously. |
| python-multipart | Handles multipart form data for file uploads and form-based login. |

## 4. Database Design

The application uses PostgreSQL with five main tables. Each table has a separate responsibility to keep ticket data and user activity organised.

| Table | Purpose |
|---|---|
| `users` | Stores login details, password hashes, user roles, department, and active status. |
| `error_tickets` | Stores the main ticket details, ticket number, creator, assigned administrator, priority, status, and due date. |
| `ticket_remarks` | Stores comments added to a ticket, the user who added each remark, and its creation time. |
| `ticket_history` | Append-only audit log with action, changed field, previous/new values, changer, and timestamp. |

### Main relationships

- One user can create many tickets; each ticket has one creator.
- A user can be assigned as the administrator for multiple tickets.
- A ticket can have multiple remarks, status-history entries, and image records.
- A user can add multiple remarks and change multiple ticket statuses. Each ticket has at most one uploaded image.

Foreign keys connect related tables. The models also define constraints and indexes for selected status, role, ticket, and timestamp fields.

## 5. Project Folder Structure

```text
ErrorLog Management/
│
├── alembic/                         # Database migration environment and revision files
│   └── versions/                    # Versioned database schema changes
│
├── app/
│   ├── api/
│   │   ├── dependency/              # Shared FastAPI dependencies and service providers
│   │   └── routers/                 # API endpoints grouped by feature
│   │
│   ├── core/                        # Application settings and security utilities
│   ├── database/                    # SQLAlchemy base, engine, and session configuration
│   ├── exceptions/                  # Custom exceptions and exception handlers
│   ├── middleware/                   # HTTP request logging middleware
│   ├── models/                       # SQLAlchemy database models
│   ├── repositories/
│   │   ├── interfaces/              # Abstract repository contracts
│   │   └── implementations/         # Database access implementations
│   ├── schemas/                      # Pydantic request and response schemas
│   ├── scripts/                      # Seed-user, ticket-number, and file-handling helpers
│   ├── services/                     # Business logic for each application feature
│   ├── utils/                        # Logging configuration and shared utilities
│   └── main.py                       # FastAPI application entry point
│
├── tests/
│   ├── routers/                     # API endpoint tests
│   ├── unit_testing/                # Service-layer unit tests
│   └── conftest.py                  # Shared fixtures and test database configuration
│
├── uploads/                          # Stored ticket image files
├── logs/                             # Application log output
├── .env.example                      # Example environment configuration
├── alembic.ini                       # Alembic configuration
├── pyproject.toml                    # Ruff and pytest configuration
├── requirements.txt                  # Python dependencies
└── README.md                         # Project documentation
```

## 6. Environment Configuration

Create a local `.env` file in the project root using `.env.example` as the reference. Replace all example values with your own configuration. Do not commit `.env` or share real credentials.

| Variable | Description |
|---|---|
| `APP_NAME`, `APP_VERSION` | Application name and version. |
| `API_PREFIX` | Common API prefix; the current example uses `/api/v1`. |
| `DEBUG` | Enables SQLAlchemy SQL echo when set to `true`; defaults to `false`. |
| `DATABASE_NAME` | PostgreSQL application database name. |
| `DATABASE_USER` | PostgreSQL username. |
| `DATABASE_PASSWORD` | PostgreSQL password. |
| `DATABASE_HOST`, `DATABASE_PORT` | PostgreSQL host and port. |
| `DATABASE_DRIVER` | SQLAlchemy driver; use `postgresql+asyncpg`. |
| `TEST_DATABASE_NAME` | Separate PostgreSQL database used by pytest. |
| `TEST_DATABASE_USER`, `TEST_DATABASE_PASSWORD` | Test database credentials. |
| `TEST_DATABASE_HOST`, `TEST_DATABASE_PORT` | Test database host and port. |
| `TEST_DATABASE_DRIVER` | Test database driver; use `postgresql+asyncpg`. |
| `JWT_SECRET_KEY` | Random secret used to sign JWTs; provide at least 32 characters. |
| `JWT_ALGORITHM` | JWT signing algorithm; configured as `HS256` in the example. |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Access-token lifetime in minutes. |
| `CORS_ORIGINS` | Comma-separated allowed frontend origins. |
| `UPLOAD_DIR` | Directory used for uploaded ticket images. |
| `ADMIN_USERNAME`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Required initial administrator account details. |
| `MAILJET_API_KEY`, `MAILJET_API_SECRET` | Mailjet API credentials. |
| `MAILJET_FROM` | Verified sender address for application emails. |
| `MAIL_FROM`, `MAIL_FROM_NAME` | Default sender address and display name. |

Create a separate test database before running the test suite. The test configuration is designed to reject using the application database as the test database.

The administrator is seeded at application startup from required
`ADMIN_USERNAME`, `ADMIN_EMAIL`, and `ADMIN_PASSWORD` settings. Startup fails if
they are missing or conflict with a non-admin account. Admin accounts cannot be
created or modified through the API. Change admin credentials in `.env`; the
seed script creates the account when missing and does not overwrite an existing
admin's credentials.

## 7. Installation and Running the Application

Commands below are intended to be run from the project root directory.

### 7.1 Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```



### 7.2 Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 7.3 Configure environment

```bash
copy .env.example .env
```


Edit `.env` and provide valid application database, test database, JWT, seed-user, and Mailjet settings. Create the PostgreSQL application database before applying migrations.

### 7.4 Apply database migrations

```bash
python -m alembic upgrade head
```

### 7.5 Start the API

```bash
uvicorn app.main:app --reload
```

The API will normally be available at `http://127.0.0.1:8000`.

## 8. API Documentation

FastAPI generates interactive API documentation automatically.

- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`
- **OpenAPI JSON:** `http://127.0.0.1:8000/openapi.json`
- The main endpoint groups are:

| Feature | Method and endpoint | Purpose |
|---|---|---|
| Authentication | `POST /auth/login` | Log in and obtain an access token. |
| Authentication | `GET /auth/me` | Retrieve the authenticated user's details. |
| Users | `/users` | Create and paginated-list users. |
| Users | `/users/{user_id}` | Retrieve or update a user. |
| Users | `/users/{user_id}/deactivate` | Deactivate a user. |
| Users | `/users/{user_id}/activate` | Reactivate a user. |
| Tickets | `POST /tickets` | Employee creates a ticket. |
| Tickets | `GET /tickets/my` | Employee lists owned tickets. |
| Tickets | `GET /tickets` | Admin lists and optionally filters tickets. |
| Tickets | `GET /tickets/{ticket_id}` | Owner or admin retrieves a ticket. |
| Tickets | `PATCH /tickets/{ticket_id}` | Admin updates ticket fields. |
| Tickets | `PATCH /tickets/{ticket_id}/status` | Admin changes ticket status. |
| Remarks | `POST /tickets/{ticket_id}/remarks` | Owner or admin adds a remark. |
| Remarks | `GET /tickets/{ticket_id}/remarks` | Owner or admin lists remarks. |
| History | `GET /tickets/{ticket_id}/history` | Admin lists ticket history. |
| History | `GET /history` | Admin lists global ticket history. |
| Ticket images | `POST /tickets/{ticket_id}/image` | Owner or admin uploads the single ticket image. |

Use Swagger UI to inspect request schemas, response schemas, required authentication, and the full set of endpoint details.

## 9. Running Tests with Pytest

The test suite is organised into router/API tests and service unit tests. The shared `tests/conftest.py` configures a separate asynchronous PostgreSQL test engine, creates and drops test tables, clears data between tests, overrides the application database dependency, and mocks email delivery.

Make sure the test database variables in `.env` point to a dedicated database before running tests.

### Run all tests

```bash
pytest
```

### Run with detailed output

```bash
pytest -v
```

### Run only router/API tests

```bash
pytest tests/api_testing -v
```

### Run only service unit tests

```bash
pytest tests/unit_testing -v
```

### Run a specific test file

```bash
pytest tests/unit_testing/test_ticket_service.py -v
```

### Run a specific test function

```bash
pytest tests/unit_testing/test_ticket_service.py::test_function_name -v
```

### Run with short summary for failures

```bash
pytest -ra
```

## 10. Database Migrations with Alembic

Alembic is configured to use the asynchronous SQLAlchemy database URL and the model metadata in `app/database/base.py`.

### Apply all migrations

```bash
alembic upgrade head
```

### Create a new migration after changing SQLAlchemy models

```bash
alembic revision --autogenerate -m "describe_your_change"
```

Review the generated migration before applying it. Autogeneration may not identify every database change correctly.

### Apply the latest migration

```bash
alembic upgrade head
```

### Check the current database revision

```bash
alembic current
```

### View migration history

```bash
alembic history
```

### Move back by one migration

```bash
alembic downgrade -1
```

### Move to the base revision

```bash
alembic downgrade base
```

### View the SQL without applying it

```bash
alembic upgrade head --sql
```

Use downgrade commands carefully, especially on databases containing important data. Always inspect migration files and back up important data before schema changes.

## 11. Code Quality with Ruff

Ruff is configured in `pyproject.toml` with a line length of 88 characters and the `E`, `F`, `I`, `UP`, and `B` rule groups.

### Check the project for lint issues

```bash
ruff check .
```

### Automatically fix supported lint issues

```bash
ruff check . --fix
```

### Format the project

```bash
ruff format .
```

### Check formatting without changing files

```bash
ruff format . --check
```

### Check a specific folder

```bash
ruff check app tests
```

## 12. File Upload Notes

Ticket images are stored in the configured `UPLOAD_DIR`. The handler accepts JPEG, PNG, and WebP images and enforces a maximum size of 2 MB. A random filename is generated and the relative path is stored on the ticket.

## 13. Logging and Error Handling

- HTTP request logging is implemented through middleware.
- Application logging configuration is maintained in `app/utils/logging_config.py`.
- Log output is written under the `logs/` directory.
- Application-specific exceptions are defined in `app/exceptions/custom_exceptions.py`.
- Centralised exception handlers convert known application errors into appropriate HTTP responses.

## 14. Important Notes

- Keep `.env` and all real credentials out of version control.
- Use a dedicated PostgreSQL database for automated tests.
- Apply Alembic migrations before starting the application against a newly created database.
- Review autogenerated migration scripts before applying them.
- Ensure the configured Mailjet sender addresses are verified with Mailjet if email notifications are required.
- The `uploads/` directory must be writable by the application process.
