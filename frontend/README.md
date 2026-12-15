# ErrorLog Frontend

The ErrorLog frontend is a browser-based interface for reporting and managing support tickets. It connects to the ErrorLog backend API and provides separate views for employees and administrators.

## What it does

ErrorLog has two dashboards. The dashboard a user sees depends on the role returned by the backend after login.

### Login page

The application starts at `index.html`, where users enter their username and password. The login form sends the credentials to the backend and stores the returned access token for the current browser session. After a successful login, the user is sent to the correct dashboard:

- Administrators go to `admin/tickets.html`.
- Employees go to `employee/tickets.html`.

The frontend checks the user's role before opening protected pages. If the session expires or the user is not allowed to open a page, the session is cleared and the user is sent back to the login page.

### Employee dashboard

The employee dashboard is used to report and follow up on issues.

- Create a ticket with a title, description, priority, and optional screenshot.
- View a list of tickets created by the logged-in employee.
- Filter the list by status, overdue tickets, or ticket number.
- Open a ticket to see its description, priority, status, due date, assigned administrator, and attached screenshot.
- Add remarks to keep the conversation about the issue in one place.
- Edit the ticket text, upload a screenshot, or remove the screenshot while the ticket is still open.

Main pages:

- `employee/tickets.html` — employee ticket dashboard and new-ticket form.
- `employee/ticket-details.html` — ticket information, screenshot, remarks, and activity.

### Administrator dashboard

The administrator dashboard is used to manage the support queue.

- View all tickets with summary counts for total, active, overdue, and employee-edited tickets.
- Filter by status, creator status, overdue state, or ticket number.
- Open a ticket to update its details, change its status, extend its due date, add remarks, and view the full history.
- View ticket screenshots and the activity history showing who changed each ticket and when.
- Open the user dashboard to create users, edit user details, and activate or deactivate employee accounts.

Main pages:

- `admin/tickets.html` — administrator ticket dashboard.
- `admin/ticket-details.html` — ticket management, remarks, screenshot, and history.
- `admin/users.html` — user management dashboard.

Ticket screenshots are displayed on the ticket details pages. The frontend sends the selected image to the backend, which stores it and returns the image URL. The page then shows the image with the rest of the ticket information.

## Project screenshots

The main screens are shown below using the images stored in `frontend/assets/`.

### Login page

![ErrorLog login page](assets/login.png)

### Employee dashboard

![ErrorLog employee dashboard](assets/Employee%20Dashboard.png)

### Administrator dashboard

![ErrorLog administrator dashboard](assets/Admin%20Dashboard.png)

### Ticket details

![ErrorLog ticket details](assets/Ticket%20view%20details.png)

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
