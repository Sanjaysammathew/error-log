import { TicketAPI } from "../api/ticket-api.js";
import { requireRole } from "../auth.js";
import { renderNavbar } from "../components/navbar.js";
import { unreadActivityLabel } from "../components/ticket-activity.js";
import { priorityBadge, statusBadge, overdueBadge } from "../components/badges.js";
import { renderPagination } from "../components/pagination.js";
import { PAGE_SIZE } from "../config.js";
import {
  escapeHtml,
  formatDate,
  handleApiError,
  initValidation,
  notify,
  setButtonLoading,
  setTableLoading,
  resetModalFormsOnClose,
} from "../utils.js";

const state = { page: 1, requestId: 0 };
let searchDebounce;
const modal = new window.bootstrap.Modal(document.querySelector("#new-ticket-modal"));

function renderTickets(response) {
  // Renders the employee ticket table and pagination.
  const visibleOpen = response.items.filter((ticket) => ["open", "in_progress"].includes(ticket.status)).length;
  const visibleOverdue = response.items.filter((ticket) => ticket.is_overdue).length;
  document.querySelector("#employee-total").textContent = response.total;
  document.querySelector("#employee-open").textContent = visibleOpen;
  document.querySelector("#employee-overdue").textContent = visibleOverdue;
  document.querySelector("#employee-page").textContent = response.items.length;
  document.querySelector("#employee-page-label").textContent = String(response.page).padStart(2, "0");
  const list = document.querySelector("#ticket-list");
  const empty = document.querySelector("#ticket-empty");
  empty.classList.toggle("d-none", response.items.length > 0);
  empty.querySelector("p").textContent = hasActiveFilters()
    ? "No tickets match the selected filters."
    : "You have not created any tickets yet.";
  const rows = document.createDocumentFragment();

  response.items.forEach((ticket) => {
    const dueDate = ticket.due_date
      ? `${escapeHtml(formatDate(ticket.due_date))}${ticket.is_overdue ? ` ${overdueBadge(true)}` : ""}`
      : "—";
    const unread = ticket.has_unread
      ? `<span class="unread-activity"><span class="unread-dot" aria-hidden="true"></span>${escapeHtml(unreadActivityLabel(ticket))}</span>`
      : "";
    const row = document.createElement("tr");
    row.classList.toggle("ticket-unread", ticket.has_unread);
    row.innerHTML = `
      <td class="text-nowrap fw-semibold">${escapeHtml(ticket.ticket_number)}</td>
      <td><span class="ticket-list-title">${escapeHtml(ticket.title)}</span>${unread}</td>
      <td>${priorityBadge(escapeHtml(ticket.priority))}</td>
      <td>${statusBadge(escapeHtml(ticket.status))}</td>
      <td class="text-nowrap">${dueDate}</td>
      <td class="text-nowrap">${escapeHtml(formatDate(ticket.created_at))}</td>
      <td class="text-end"><a class="btn btn-sm btn-outline-primary" href="/employee/ticket-details.html?id=${encodeURIComponent(ticket.id)}">View</a></td>`;
    rows.appendChild(row);
  });
  list.replaceChildren(rows);

  renderPagination("#ticket-pagination", response, (page) => {
    state.page = page;
    loadTickets();
  });
}

async function loadTickets(showLoading = true) {
  // Loads the employee ticket page using the current filters.
  const list = document.querySelector("#ticket-list");
  const requestId = ++state.requestId;
  if (showLoading) setTableLoading(list, 7, true);
  try {
    const status = document.querySelector("#status-filter").value;
    const overdue = document.querySelector("#overdue-filter").value === "true";
    const response = await TicketAPI.getMine(state.page, PAGE_SIZE, {
      status,
      overdue,
      ticket_number: document.querySelector("#ticket-search").value.trim(),
    });
    if (requestId !== state.requestId) return;
    renderTickets(response);
  } catch (error) {
    if (requestId !== state.requestId) return;
    if (showLoading) {
      setTableLoading(list, 7, false);
      handleApiError(error);
    } else {
      console.error("Unable to refresh employee ticket list.", error);
    }
  }
}

function hasActiveFilters() {
  // Reports whether any employee ticket filter is selected.
  return Boolean(
    document.querySelector("#ticket-search").value.trim()
    || document.querySelector("#status-filter").value
    || document.querySelector("#overdue-filter").value
  );
}

function reloadFromFilterChange() {
  // Resets pagination and reloads tickets after a filter change.
  state.page = 1;
  void loadTickets();
}

function validateImage(file) {
  // Validates an optional ticket image's type and size.
  if (!file) return true;
  const validType = ["image/jpeg", "image/png"].includes(file.type);
  if (!validType || file.size > 2 * 1024 * 1024) {
    notify.error("Please choose a JPG or PNG image up to 2 MB.");
    return false;
  }
  return true;
}

async function createTicket() {
  // Creates a ticket and optionally uploads its image.
  const button = "#create-ticket-button";
  const image = document.querySelector("#ticket-image").files[0];
  if (!validateImage(image)) return;

  setButtonLoading(button, true);
  try {
    const ticket = await TicketAPI.create({
      title: document.querySelector("#ticket-title").value.trim(),
      description: document.querySelector("#ticket-description").value.trim() || null,
      priority: document.querySelector("#ticket-priority").value,
    });
    if (image) {
      try {
        await TicketAPI.uploadImage(ticket.id, image);
      } catch (error) {
        console.error("Ticket was created, but its image upload failed.", error);
        notify.warning("Ticket was saved without the image.");
        document.querySelector("#new-ticket-form").reset();
        modal.hide();
        state.page = 1;
        await loadTickets();
        return;
      }
    }
    notify.success("Ticket created successfully.");
    document.querySelector("#new-ticket-form").reset();
    modal.hide();
    state.page = 1;
    await loadTickets();
  } catch (error) {
    handleApiError(error);
  } finally {
    setButtonLoading(button, false);
  }
}

class EmployeeTicketsPage {
  static async init() {
  // Initializes employee ticket-list controls and initial data.
  const user = await requireRole("employee");
  if (!user) return;

  renderNavbar("#navbar", user);
  ["#status-filter", "#overdue-filter"].forEach((selector) => {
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
  resetModalFormsOnClose("#new-ticket-modal");
  initValidation(
    "#new-ticket-form",
    {
      title: {
        required: true,
        minlength: 3,
        maxlength: 150,
        titleFormat: true,
      },
      description: { required: true, descriptionFormat: true },
    },
    {
      title: {
        required: "Title is required.",
        minlength: "Enter at least 3 characters.",
        maxlength: "Title cannot exceed 150 characters.",
        titleFormat: "Use letters, numbers, spaces, and common punctuation, including at least one letter.",
      },
      description: {
        required: "Description is required.", descriptionFormat: "Use 10–255 characters with at least 3 letters.",
      },
    },
    createTicket,
  );
  await loadTickets();
  window.setInterval(() => { void loadTickets(false); }, 30000);
  }
}

EmployeeTicketsPage.init();
