import { TicketAPI } from "../api/ticket-api.js";
import { requireRole } from "../auth.js";
import { renderNavbar } from "../components/navbar.js";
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
} from "../utils.js";

const state = { page: 1 };
const modal = new window.bootstrap.Modal(document.querySelector("#new-ticket-modal"));

function renderTickets(response) {
  const visibleOpen = response.items.filter((ticket) => ["open", "in_progress"].includes(ticket.status)).length;
  const visibleOverdue = response.items.filter((ticket) => ticket.is_overdue).length;
  document.querySelector("#employee-total").textContent = response.total;
  document.querySelector("#employee-open").textContent = visibleOpen;
  document.querySelector("#employee-overdue").textContent = visibleOverdue;
  document.querySelector("#employee-page").textContent = response.items.length;
  document.querySelector("#employee-page-label").textContent = String(response.page).padStart(2, "0");
  const list = document.querySelector("#ticket-list");
  const empty = document.querySelector("#ticket-empty");
  setTableLoading(list, 7, false);
  empty.classList.toggle("d-none", response.items.length > 0);

  response.items.forEach((ticket) => {
    const dueDate = ticket.due_date
      ? `${escapeHtml(formatDate(ticket.due_date))}${ticket.is_overdue ? ` ${overdueBadge(true)}` : ""}`
      : "—";
    const row = document.createElement("tr");
    row.innerHTML = `
      <td class="text-nowrap fw-semibold">${escapeHtml(ticket.ticket_number)}</td>
      <td>${escapeHtml(ticket.title)}</td>
      <td>${priorityBadge(escapeHtml(ticket.priority))}</td>
      <td>${statusBadge(escapeHtml(ticket.status))}</td>
      <td class="text-nowrap">${dueDate}</td>
      <td class="text-nowrap">${escapeHtml(formatDate(ticket.created_at))}</td>
      <td class="text-end"><a class="btn btn-sm btn-outline-primary" href="/employee/ticket-details.html?id=${encodeURIComponent(ticket.id)}">View</a></td>`;
    list.appendChild(row);
  });

  renderPagination("#ticket-pagination", response, (page) => {
    state.page = page;
    loadTickets();
  });
}

async function loadTickets() {
  const list = document.querySelector("#ticket-list");
  setTableLoading(list, 7, true);
  try {
    renderTickets(await TicketAPI.getMine(state.page, PAGE_SIZE));
  } catch (error) {
    setTableLoading(list, 7, false);
    handleApiError(error);
  }
}

function validateImage(file) {
  if (!file) return true;
  const validType = ["image/jpeg", "image/png"].includes(file.type);
  if (!validType || file.size > 2 * 1024 * 1024) {
    notify.error("Please choose a JPG or PNG image up to 2 MB.");
    return false;
  }
  return true;
}

async function createTicket() {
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
    if (image) await TicketAPI.uploadImage(ticket.id, image);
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

async function init() {
  const user = await requireRole("employee");
  if (!user) return;

  renderNavbar("#navbar", user);
  initValidation(
    "#new-ticket-form",
    {
      title: { required: true, minlength: 3, maxlength: 100 },
      description: { maxlength: 255 },
    },
    {
      title: { required: "Title is required.", minlength: "Enter at least 3 characters." },
      description: { maxlength: "Description cannot exceed 255 characters." },
    },
    createTicket,
  );
  await loadTickets();
}

init();
