import { escapeHtml, notify } from "../utils.js";
import { logout } from "../auth.js";
import { TicketAPI } from "../api/ticket-api.js";

let previousUnreadCount = null;
let unreadCountTimer = null;
let unreadCountRequest = null;

export async function refreshUnreadCount({
  notifyOnIncrease = false,
  force = false,
} = {}) {
  const badge = document.querySelector("#navbar-unread-count");
  if (!badge) return null;
  if (unreadCountRequest) {
    if (force) {
      await unreadCountRequest;
      return refreshUnreadCount({ notifyOnIncrease });
    }
    return unreadCountRequest;
  }

  unreadCountRequest = TicketAPI.getUnreadCount()
    .then(({ count }) => {
      const previousCount = previousUnreadCount;
      previousUnreadCount = count;
      badge.textContent = String(count);
      badge.classList.toggle("d-none", count === 0);
      badge.setAttribute(
        "aria-label",
        `${count} unread ticket${count === 1 ? "" : "s"}`,
      );
      if (notifyOnIncrease && previousCount !== null && count > previousCount) {
        const newCount = count - previousCount;
        notify.info(
          `${newCount} new unread ticket${newCount === 1 ? "" : "s"}.`,
        );
      }
      return count;
    })
    .finally(() => {
      unreadCountRequest = null;
    });

  return unreadCountRequest;
}

function logUnreadCountError(error) {
  // Logs failures while refreshing the unread ticket count.
  console.error("Unable to refresh unread ticket count.", error);
}

export function renderNavbar(container, user) {
  const element = typeof container === "string" ? document.querySelector(container) : container;
  if (!element) return;

  const currentPath = window.location.pathname.replace(/\/+$/, "");
  const ticketsActive = user?.role === "admin"
    ? currentPath.endsWith("/admin/tickets.html") || currentPath.endsWith("/admin/ticket-details.html")
    : currentPath.endsWith("/employee/tickets.html") || currentPath.endsWith("/employee/ticket-details.html");
  const usersActive = user?.role === "admin" && currentPath.endsWith("/admin/users.html");
  const navLinks = user?.role === "admin"
    ? `<a class="nav-link${ticketsActive ? " active" : ""}" href="/admin/tickets.html"${ticketsActive ? ' aria-current="page"' : ""}>Tickets</a>
        <a class="nav-link${usersActive ? " active" : ""}" href="/admin/users.html"${usersActive ? ' aria-current="page"' : ""}>Users</a>`
    : `<a class="nav-link${ticketsActive ? " active" : ""}" href="/employee/tickets.html"${ticketsActive ? ' aria-current="page"' : ""}>My tickets</a>`;
  const ticketsUrl = user?.role === "admin"
    ? "/admin/tickets.html"
    : "/employee/tickets.html";

  element.innerHTML = `
    <nav class="navbar navbar-expand-lg app-navbar">
      <div class="container">
        <a class="navbar-brand d-flex align-items-center gap-2 fw-semibold" href="/index.html">
          <i class="bi bi-activity" aria-hidden="true"></i>
          <span>ErrorLog</span>
        </a>
        <a class="nav-link nav-unread-link d-flex align-items-center gap-2" href="${ticketsUrl}" aria-label="Unread tickets">
          <i class="bi bi-bell" aria-hidden="true"></i>
          <span class="d-none d-md-inline">Unread</span>
          <span class="badge text-bg-danger d-none" id="navbar-unread-count" aria-live="polite">0</span>
        </a>
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#app-nav-menu" aria-controls="app-nav-menu" aria-expanded="false" aria-label="Toggle navigation">
          <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse" id="app-nav-menu">
          <div class="navbar-nav app-nav-links">
            ${navLinks}
          </div>
          <div class="navbar-account">
            <div class="navbar-account-user">
              <span class="navbar-username text-white">${escapeHtml(user?.username || user?.email || "User")}</span>
              <span class="badge role-badge">${escapeHtml(user?.role || "")}</span>
            </div>
            <button type="button" class="btn btn-outline-light btn-sm js-logout">Log out</button>
          </div>
        </div>
      </div>
    </nav>`;

  element.querySelector(".js-logout").addEventListener("click", logout);
  const navMenu = element.querySelector("#app-nav-menu");
  navMenu.querySelectorAll(".app-nav-links .nav-link").forEach((link) => {
    link.addEventListener("click", () => {
      const collapse = window.bootstrap?.Collapse;
      if (navMenu.classList.contains("show") && collapse) {
        collapse.getOrCreateInstance(navMenu).hide();
      }
    });
  });
  if (unreadCountTimer !== null) window.clearInterval(unreadCountTimer);
  previousUnreadCount = null;
  void refreshUnreadCount().catch(logUnreadCountError);
  unreadCountTimer = window.setInterval(() => {
    void refreshUnreadCount({ notifyOnIncrease: true }).catch(logUnreadCountError);
  }, 30000);
}
