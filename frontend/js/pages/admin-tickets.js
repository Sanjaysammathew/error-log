import { TicketAPI } from "../api/ticket-api.js";
import { requireRole } from "../auth.js";
import { renderNavbar } from "../components/navbar.js";
import { unreadActivityLabel } from "../components/ticket-activity.js";
import { overdueBadge, priorityBadge, statusBadge } from "../components/badges.js";
import { renderPagination } from "../components/pagination.js";
import { PAGE_SIZE } from "../config.js";
import { escapeHtml, formatDate, handleApiError, notify, setTableLoading } from "../utils.js";

const state = { page: 1, requestId: 0 };
let searchDebounce;

function renderTickets(response) {
  // Renders the administrator ticket table and pagination.
  const visibleOpen = response.items.filter((ticket) => ["open", "in_progress"].includes(ticket.status)).length;
  const visibleOverdue = response.items.filter((ticket) => ticket.is_overdue).length;
  const visibleEdited = response.items.filter((ticket) => ticket.last_edited_by_employee).length;
  document.querySelector("#admin-total").textContent = response.total;
  document.querySelector("#admin-open").textContent = visibleOpen;
  document.querySelector("#admin-overdue").textContent = visibleOverdue;
  document.querySelector("#admin-edited").textContent = visibleEdited;
  document.querySelector("#admin-page-label").textContent = String(response.page).padStart(2, "0");
  const list = document.querySelector("#ticket-list");
  const empty = document.querySelector("#ticket-empty");
  empty.classList.toggle("d-none", response.items.length > 0);
  empty.querySelector("p").textContent = hasActiveFilters()
    ? "No tickets match the selected filters."
    : "No tickets match the selected filters.";
  const rows = document.createDocumentFragment();

  response.items.forEach((ticket) => {
    const creator = ticket.created_by?.username || "Unknown user";
    const createdBy = `${escapeHtml(creator)}${ticket.creator_active ? "" : ' <span class="badge text-bg-secondary">User deactivated</span>'}`;
    const dueDate = ticket.due_date
      ? `${escapeHtml(formatDate(ticket.due_date))}${ticket.is_overdue ? ` ${overdueBadge(true)}` : ""}`
      : "—";
    const edited = ticket.last_edited_by_employee ? ' <span class="badge text-bg-warning">Edited by employee</span>' : "";
    const unread = ticket.has_unread
      ? `<span class="unread-activity"><span class="unread-dot" aria-hidden="true"></span>${escapeHtml(unreadActivityLabel(ticket))}</span>`
      : "";
    const row = document.createElement("tr");
    row.classList.toggle("ticket-unread", ticket.has_unread);
    row.innerHTML = `
      <td class="text-nowrap fw-semibold">${escapeHtml(ticket.ticket_number)}</td>
      <td><span class="ticket-list-title">${escapeHtml(ticket.title)}</span>${unread}</td>
      <td>${createdBy}</td>
      <td>${priorityBadge(ticket.priority)}</td>
      <td>${statusBadge(ticket.status)}${edited}</td>
      <td class="text-nowrap">${dueDate}</td>
      <td class="text-nowrap">${escapeHtml(formatDate(ticket.created_at))}</td>
      <td class="text-end"><a class="btn btn-sm btn-outline-primary" href="/admin/ticket-details.html?id=${encodeURIComponent(ticket.id)}">View</a></td>`;
    rows.appendChild(row);
  });
  list.replaceChildren(rows);

  renderPagination("#ticket-pagination", response, (page) => {
    state.page = page;
    loadTickets();
  });
}

async function loadTickets(showLoading = true) {
  // Loads the administrator ticket page using current filters.
  const list = document.querySelector("#ticket-list");
  const requestId = ++state.requestId;
  if (showLoading) setTableLoading(list, 8, true);
  try {
    const status = document.querySelector("#status-filter").value;
    const creatorValue = document.querySelector("#creator-filter").value;
    const overdue = document.querySelector("#overdue-filter").value === "true";
    const response = await TicketAPI.getAll(state.page, PAGE_SIZE, {
      status,
      creator_active: creatorValue === "" ? "" : creatorValue === "true",
      overdue,
      ticket_number: document.querySelector("#ticket-search").value.trim(),
    });
    if (requestId !== state.requestId) return;
    renderTickets(response);
  } catch (error) {
    if (requestId !== state.requestId) return;
    if (showLoading) {
      setTableLoading(list, 8, false);
      handleApiError(error);
    } else {
      console.error("Unable to refresh admin ticket list.", error);
    }
  }
}

function hasActiveFilters() {
  // Reports whether any administrator ticket filter is selected.
  return Boolean(
    document.querySelector("#ticket-search").value.trim()
    || document.querySelector("#status-filter").value
    || document.querySelector("#creator-filter").value
    || document.querySelector("#overdue-filter").value
  );
}

function reloadFromFilterChange() {
  // Resets pagination and reloads tickets after a filter change.
  state.page = 1;
  void loadTickets();
}

class AdminTicketsPage {
  static async init() {
  // Initializes administrator ticket-list controls and data.
  const user = await requireRole("admin");
  if (!user) return;
  renderNavbar("#navbar", user);
  ["#status-filter", "#creator-filter", "#overdue-filter"].forEach((selector) => {
    document.querySelector(selector).addEventListener("change", () => {
      reloadFromFilterChange();
    });
  });
  document.querySelector("#ticket-search").addEventListener("input", () => {
    window.clearTimeout(searchDebounce);
    searchDebounce = window.setTimeout(reloadFromFilterChange, 400);
  });
  document.querySelector("#ticket-search").addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
      window.clearTimeout(searchDebounce);
      reloadFromFilterChange();
    }
  });
  document.querySelector("#clear-filters").addEventListener("click", () => {
    document.querySelector("#ticket-search").value = "";
    reloadFromFilterChange();
  });
  await loadTickets();
  window.setInterval(() => { void loadTickets(false); }, 30000);
  }
}

AdminTicketsPage.init();
