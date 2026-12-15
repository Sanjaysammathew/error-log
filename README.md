# ErrorLog

ErrorLog is an issue-tracking app for teams. Employees report technical problems
as tickets and follow their progress; administrators coordinate the response,
manage accounts, and keep an audit trail of ticket activity.

## What the app does

- **Employees** sign in, submit tickets, attach supporting images, add remarks,
  and track their own tickets.
- **Administrators** review and filter tickets, assign and update them, manage
  employee accounts, and view ticket history.
- Tickets move through **Open**, **In progress**, **Resolved**, and **Closed**
  statuses, with **Low**, **Medium**, or **High** priority.
- The API provides role-based access, paginated lists, and optional email
  notifications when mail settings are configured.

## Technology and layout

- **Frontend:** HTML, CSS, Bootstrap, and JavaScript ES modules. No frontend
  build step is required.
- **Backend:** Python, FastAPI, Pydantic, and asynchronous SQLAlchemy.
- **Data and migrations:** PostgreSQL and Alembic.
- **Authentication:** bearer tokens (JWT) with employee and administrator roles.

```text
backend/
  app/                 API routes, models, schemas, services, repositories
  alembic/             Database migrations
  tests/               API, integration, and unit tests
frontend/
  admin/               Administrator pages
  employee/            Employee pages
  js/                  API clients and page behavior
  css/                 Shared styles
```

## Requirements

- Python 3.10+
- PostgreSQL

## Configure and run the backend

In PowerShell, from the repository root:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `backend/.env` and set the PostgreSQL connection details, a random
`JWT_SECRET_KEY` of at least 32 characters, and the initial admin's
`ADMIN_USERNAME`, `ADMIN_EMAIL`, and `ADMIN_PASSWORD`. Create the PostgreSQL
database first. Keep `.env` and its credentials private.

Then, from `backend/`:

```powershell
python -m alembic upgrade head
uvicorn app.main:app --reload
```

The API runs at <http://127.0.0.1:8000>. Interactive API documentation is at
<http://127.0.0.1:8000/docs>.

## Run the frontend

In a second PowerShell window, from the repository root:

```powershell
cd frontend
python -m http.server 3000
```

Open <http://127.0.0.1:3000>. Serve the frontend over HTTP rather than opening
`index.html` directly. The default API address is `http://127.0.0.1:8000`; to
change it, update `frontend/js/config.js`. If you change the frontend origin,
add it to `CORS_ORIGINS` in `backend/.env`.

## Tests

Set the `TEST_DATABASE_*` values in `backend/.env` to a separate PostgreSQL test
database, and create that database before running tests. From `backend/`:

```powershell
python -m pytest
```
