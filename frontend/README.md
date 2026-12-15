# ErrorLog Management frontend

This folder contains the shared frontend foundation for the ErrorLog Management application. The code is organized by responsibility: API access lives in `js/api/`, authentication in `js/auth.js`, shared helpers in `js/utils.js`, and reusable UI pieces in `js/components/`.

The frontend uses HTML, Bootstrap 5, jQuery, Axios, and vanilla JavaScript ES modules. Serve it over HTTP (for example, with VS Code Live Server); do not open `index.html` directly as `file://`, because browser module imports and API requests require an HTTP origin.


python -m http.server 3000
http://127.0.0.1:3000/index.html
