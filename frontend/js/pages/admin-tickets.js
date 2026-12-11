import { TicketAPI } from "../api/ticket-api.js";
import { requireRole } from "../auth.js";
import { renderNavbar } from "../components/navbar.js";
import { overdueBadge, priorityBadge, statusBadge } from "../components/badges.js";
import { renderPagination } from "../components/pagination.js";
import { PAGE_SIZE } from "../config.js";
import { escapeHtml, formatDate, handleApiError, setTableLoading } from "../utils.js";

const state = { page: 1 };

function renderTickets(response) {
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
  setTableLoading(list, 8, false);
  empty.classList.toggle("d-none", response.items.length > 0);

  response.items.forEach((ticket) => {
    const creator = ticket.created_by?.username || "Unknown user";
    const createdBy = `${escapeHtml(creator)}${ticket.creator_active ? "" : ' <span class="badge text-bg-secondary">User deactivated</span>'}`;
    const dueDate = ticket.due_date
      ? `${escapeHtml(formatDate(ticket.due_date))}${ticket.is_overdue ? ` ${overdueBadge(true)}` : ""}`
      : "—";
    const edited = ticket.last_edited_by_employee ? ' <span class="badge text-bg-warning">Edited by employee</span>' : "";
    const row = document.createElement("tr");
    row.innerHTML = `
      <td class="text-nowrap fw-semibold">${escapeHtml(ticket.ticket_number)}</td>
      <td>${escapeHtml(ticket.title)}</td>
      <td>${createdBy}</td>
      <td>${priorityBadge(ticket.priority)}</td>
      <td>${statusBadge(ticket.status)}${edited}</td>
      <td class="text-nowrap">${dueDate}</td>
      <td class="text-nowrap">${escapeHtml(formatDate(ticket.created_at))}</td>
      <td class="text-end"><a class="btn btn-sm btn-outline-primary" href="/admin/ticket-details.html?id=${encodeURIComponent(ticket.id)}">View</a></td>`;
    list.appendChild(row);
  });

  renderPagination("#ticket-pagination", response, (page) => {
    state.page = page;
    loadTickets();
  });
}

async function loadTickets() {
  const list = document.querySelector("#ticket-list");
  setTableLoading(list, 8, true);
  try {
    const status = document.querySelector("#status-filter").value;
    const creatorValue = document.querySelector("#creator-filter").value;
    renderTickets(await TicketAPI.getAll(state.page, PAGE_SIZE, {
      status,
      creator_active: creatorValue === "" ? "" : creatorValue === "true",
    }));
  } catch (error) {
    setTableLoading(list, 8, false);
    handleApiError(error);
  }
}

async function init() {
  const user = await requireRole("admin");
  if (!user) return;
  renderNavbar("#navbar", user);
  ["#status-filter", "#creator-filter"].forEach((selector) => {
    document.querySelector(selector).addEventListener("change", () => {
      state.page = 1;
      loadTickets();
    });
  });
  await loadTickets();
}

init();
