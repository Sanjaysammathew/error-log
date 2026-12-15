# ErrorLog

ErrorLog is a role-based error and issue management system. Employees report technical problems as tickets, add supporting images and remarks, and follow progress. Administrators triage tickets, manage users, update status and priority, and review the complete activity history.

## Features

- JWT authentication with protected API routes.
- Two roles: `admin` and `employee`.
- Ticket creation, assignment, filtering, pagination, and unread counts.
- Statuses: `open`, `in_progress`, `resolved`, and `closed`.
- Priorities: `low`, `medium`, and `high`.
- Image attachments served from the backend `/uploads` directory.
- Remarks, status changes, due-date extensions, and audit history.
- User activation/deactivation and administrator-managed accounts.
- Optional email notifications through Mailjet.
- Request logging, centralized exception handling, validation, and migrations.

## Architecture

```text
Browser
  └── Static HTML/CSS/JavaScript frontend
        └── REST API with bearer JWT authentication
              └── FastAPI application
                    ├── Routers       HTTP endpoints and authorization
                    ├── Services      Business rules and workflows
                    ├── Repositories  Database access
                    ├── Schemas       Pydantic validation
                    ├── Models        SQLAlchemy entities
                    └── PostgreSQL    Persistent data and migrations
```

The frontend is a static application and requires no Node.js build step. It communicates with the backend through the API clients in `frontend/js/api/`.

## Technology stack

### Backend

- Python 3.10+; formatting/linting targets Python 3.12
- FastAPI and Uvicorn
- Pydantic and `pydantic-settings`
- Asynchronous SQLAlchemy with `asyncpg`
- PostgreSQL and Alembic
- PyJWT bearer tokens
- Argon2 password hashing through `pwdlib`
- `aiofiles` and Pillow for image uploads
- Pytest, pytest-asyncio, and HTTPX

### Frontend

- Semantic HTML, shared CSS, Bootstrap, and modern JavaScript ES modules
- API clients in `frontend/js/api/`
- Shared UI components for navigation, badges, pagination, and ticket activity
- Page modules for login, employee tickets, employee details, admin tickets, admin details, and user administration
- jQuery validation helpers in `frontend/js/utils.js`

## Roles and permissions

| Capability | Employee | Administrator |
|---|:---:|:---:|
| Sign in and view own profile | Yes | Yes |
| Create and view own tickets | Yes | No |
| View and filter all tickets | No | Yes |
| Update own ticket details | Yes | No |
| Assign or administrate tickets | No | Yes |
| Change status or extend due dates | No | Yes |
| Add remarks to permitted tickets | Yes | Yes |
| Upload/delete ticket images | Yes | No |
| View ticket history | Limited | Yes |
| Create, update, activate, or deactivate users | No | Yes |

Backend authorization is enforced by the `require_roles` dependency. Frontend restrictions are only a user-interface convenience.

## Project layout

```text
Error_Log_UI/
├── backend/
│   ├── app/
│   │   ├── api/routers/       Auth, users, tickets, remarks, history, images
│   │   ├── core/              Settings and security
│   │   ├── database/          Async engine and sessions
│   │   ├── exceptions/        Exception types and handlers
│   │   ├── middleware/        Request logging
│   │   ├── models/            SQLAlchemy entities and enums
│   │   ├── repositories/      Database access layer
│   │   ├── schemas/           Pydantic request/response schemas
│   │   └── services/          Authentication and business logic
│   ├── alembic/               Database migrations
│   ├── tests/                 Unit, integration, and API tests
│   ├── uploads/               Ticket images
│   ├── .env.example           Configuration template
│   └── requirements.txt       Python dependencies
└── frontend/
    ├── admin/                 Administrator pages
    ├── employee/              Employee pages
    ├── js/api/                REST API clients
    ├── js/components/         Reusable components
    ├── js/pages/              Page-specific behavior
    ├── css/                   Shared styling
    ├── assets/                Visual assets
    └── index.html             Login/landing page
```

## Configuration

Copy `backend/.env.example` to `backend/.env`. Settings are loaded through Pydantic Settings.

| Variable group | Purpose |
|---|---|
| `DATABASE_*` | PostgreSQL driver, host, port, database, and credentials |
| `TEST_DATABASE_*` | Separate database used by tests |
| `JWT_SECRET_KEY` | Token signing secret; use a random value of 32+ characters |
| `JWT_ALGORITHM` / `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Token signing and lifetime |
| `CORS_ORIGINS` | Comma-separated frontend origins allowed by the API |
| `UPLOAD_DIR` | Ticket image storage directory |
| `ADMIN_*` | Optional administrator account seeded at startup |
| `MAILJET_*` / `MAIL_*` | Optional email notification settings |

Never commit `.env`, passwords, JWT secrets, or Mailjet credentials. The frontend API address is configured in `frontend/js/config.js`:

```js
export const SERVER_URL = "http://127.0.0.1:8000";
```

## Local setup

Create the PostgreSQL application and test databases, then configure `backend/.env`.

### Start the backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m alembic upgrade head
uvicorn app.main:app --reload
```

The API runs at <http://127.0.0.1:8000>. Documentation is available at <http://127.0.0.1:8000/docs> and <http://127.0.0.1:8000/redoc>.

### Start the frontend

In a second terminal:

```powershell
cd frontend
python -m http.server 3000
```

Open <http://127.0.0.1:3000>. Serve the frontend over HTTP rather than opening `index.html` directly. If the port or API address changes, update both `frontend/js/config.js` and `CORS_ORIGINS`.

## API overview

After login, send the returned token as `Authorization: Bearer <access-token>`.

| Area | Main routes |
|---|---|
| Authentication | `POST /login`, `GET /me` |
| Tickets | `POST /tickets`, `GET /tickets`, `GET /tickets/my`, `GET /tickets/{id}` |
| Ticket changes | `PATCH /tickets/{id}`, `PATCH /tickets/my/{id}`, `PATCH /tickets/{id}/status` |
| Workflow | `POST /tickets/{id}/seen`, `POST /tickets/{id}/extend-due-date` |
| Remarks | `POST /remarks`, `GET /remarks/{ticket_id}/remarks` |
| History | `GET /tickets/{ticket_id}/history`, `GET /history` |
| Images | `POST /tickets/{ticket_id}/images`, `DELETE /tickets/{ticket_id}/images/{image_id}` |
| Users | `POST /users`, `GET /users`, `PATCH /users/{id}`, activation/deactivation routes |

Exact request and response schemas are available in the interactive `/docs` page.

## Testing and migrations

Configure the separate `TEST_DATABASE_*` variables and run from `backend/`:

```powershell
python -m pytest
```

The suite includes unit, integration, and API tests. Ruff configuration is in `backend/pyproject.toml`.

Apply migrations with:

```powershell
python -m alembic upgrade head
```

Generate a migration after a reviewed model change with:

```powershell
python -m alembic revision --autogenerate -m "describe the change"
```

## Security and operations

- Use HTTPS and a strong unique JWT secret outside local development.
- Restrict `CORS_ORIGINS` to trusted origins.
- Keep uploads, logs, and environment files out of source control.
- Back up PostgreSQL and the uploads directory.
- Use a separate database user with only required permissions.
- Review ticket history when investigating changes.

## License

No license has been declared for this project yet.
