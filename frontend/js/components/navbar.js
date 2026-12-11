import { escapeHtml } from "../utils.js";
import { logout } from "../auth.js";

export function renderNavbar(container, user) {
  const element = typeof container === "string" ? document.querySelector(container) : container;
  if (!element) return;

  const adminLinks = user?.role === "admin"
    ? `<div class="d-flex align-items-center gap-3 me-auto ms-lg-4">
        <a class="nav-link p-0" href="/admin/tickets.html">Tickets</a>
        <a class="nav-link p-0" href="/admin/users.html">Users</a>
      </div>`
    : `<div class="d-flex align-items-center gap-3 me-auto ms-lg-4">
        <a class="nav-link p-0" href="/employee/tickets.html">My tickets</a>
      </div>`;

  element.innerHTML = `
    <nav class="navbar navbar-expand-lg app-navbar">
      <div class="container">
        <a class="navbar-brand d-flex align-items-center gap-2 fw-semibold" href="/index.html">
          <i class="bi bi-activity" aria-hidden="true"></i>
          <span>ErrorLog <span class="app-muted fw-normal">/ observability</span></span>
        </a>
        ${adminLinks}
        <div class="d-flex align-items-center gap-2 ms-auto">
          <span class="environment-badge d-none d-md-inline-flex">PRODUCTION</span>
          <span class="workspace-status d-none d-sm-inline-flex"><span class="live-dot"></span>LIVE</span>
          <span class="text-white">${escapeHtml(user?.username || user?.email || "User")}</span>
          <span class="badge role-badge">${escapeHtml(user?.role || "")}</span>
          <button type="button" class="btn btn-outline-light btn-sm js-logout">Log out</button>
        </div>
      </div>
    </nav>`;

  element.querySelector(".js-logout").addEventListener("click", logout);
}
