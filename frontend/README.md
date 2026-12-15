# ErrorLog Frontend

The ErrorLog frontend is a browser-based interface for reporting and managing support tickets. It connects to the ErrorLog backend API and provides separate views for employees and administrators.

## What it does

- Lets employees create tickets, view their tickets, add remarks, and manage ticket images when allowed.
- Lets administrators view and manage all tickets, users, statuses, due dates, remarks, and ticket history.
- Provides login, role-based navigation, pagination, loading states, validation, and notifications.

The frontend uses HTML, Bootstrap, jQuery, Axios, and native JavaScript ES modules. It does not have a separate build step.

## Run it locally

Start the backend first. By default, the frontend expects the API at:

```text
http://127.0.0.1:8000
```

From the repository root, serve the frontend over HTTP:

```powershell
cd frontend
python -m http.server 3000
```

Open:

```text
http://127.0.0.1:3000/index.html
```

Do not open the HTML files directly with `file://`; browser modules and API requests require an HTTP server.

## Configuration

Edit [`js/config.js`](js/config.js) if the backend runs at a different address:

```js
export const SERVER_URL = "http://127.0.0.1:8000";
export const API_BASE_URL = SERVER_URL;
```

The backend must allow the frontend origin through its CORS settings.

## Main folders

```text
frontend/
├── admin/       Administrator pages
├── employee/    Employee pages
├── css/         Shared styles
└── js/
    ├── api/       Backend API clients
    ├── components/Reusable UI components
    ├── pages/     Page-specific behavior
    ├── auth.js    Login session and role checks
    └── utils.js   Shared validation, formatting, and UI helpers
```

Users sign in through `index.html`. After login, they are redirected to the employee or administrator pages according to their backend role.
