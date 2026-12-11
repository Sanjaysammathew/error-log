import { HistoryAPI } from "../api/history-api.js";
import { RemarkAPI } from "../api/remark-api.js";
import { TicketAPI } from "../api/ticket-api.js";
import { requireRole } from "../auth.js";
import { renderNavbar } from "../components/navbar.js";
import { overdueBadge, priorityBadge, roleBadge, statusBadge } from "../components/badges.js";
import { renderPagination } from "../components/pagination.js";
import { PAGE_SIZE } from "../config.js";
import {
  escapeHtml,
  formatDate,
  getImageUrl,
  handleApiError,
  initValidation,
  notify,
  setButtonLoading,
  confirmAction,
} from "../utils.js";

const ticketId = Number(new URLSearchParams(window.location.search).get("id"));
const state = { ticket: null, user: null, remarksPage: 1, historyPage: 1 };
const editModal = new window.bootstrap.Modal(document.querySelector("#edit-ticket-modal"));
const extendModal = new window.bootstrap.Modal(document.querySelector("#extend-due-date-modal"));
const uploadModal = new window.bootstrap.Modal(document.querySelector("#upload-image-modal"));

function isNotFound(error) {
  return error?.response?.status === 404;
}

function goBackWithError(message) {
  notify.error(message);
  window.setTimeout(() => { window.location.href = "/admin/tickets.html"; }, 300);
}

function renderDetails(ticket) {
  const image = ticket.image_url
    ? `<a href="${escapeHtml(getImageUrl(ticket.image_url))}" target="_blank" rel="noopener noreferrer"><img class="ticket-image" src="${escapeHtml(getImageUrl(ticket.image_url))}" alt="Screenshot for ${escapeHtml(ticket.ticket_number)}" /></a>`
    : "<p class=\"app-muted mb-0\">No image</p>";
  const dueDate = ticket.due_date
    ? `${escapeHtml(formatDate(ticket.due_date))}${ticket.is_overdue ? ` ${overdueBadge(true)}` : ""}`
    : "—";
  const canEdit = ["open", "in_progress"].includes(ticket.status);
  const canUpload = canEdit && !ticket.image_url;
  const createdBy = `${escapeHtml(ticket.created_by?.username || "Unknown user")}${ticket.creator_active ? "" : ' <span class="badge text-bg-secondary">User deactivated</span>'}`;

  document.querySelector("#ticket-details").innerHTML = `
    <section class="app-card p-4 p-md-5">
      <div class="d-flex flex-wrap align-items-start justify-content-between gap-3 mb-4">
        <div><p class="eyebrow text-primary fw-semibold mb-2">${escapeHtml(ticket.ticket_number)}</p><h1 class="h2 mb-0">${escapeHtml(ticket.title)}</h1></div>
        <div class="d-flex flex-wrap gap-2">
          ${canEdit ? '<button class="btn btn-outline-primary" id="edit-ticket-button" type="button">Edit</button><button class="btn btn-outline-primary" id="extend-due-date-button-trigger" type="button">Extend due date</button>' : ""}
          ${canUpload ? '<button class="btn btn-outline-primary" id="upload-image-button-trigger" type="button">Upload image</button>' : ""}
        </div>
      </div>
      <div class="row g-4">
        <div class="col-lg-8">
          <h2 class="h6 text-uppercase app-muted">Description</h2><p class="ticket-description">${escapeHtml(ticket.description || "No description")}</p>
          <h2 class="h6 text-uppercase app-muted mt-4">Screenshot</h2><div>${image}</div>
        </div>
        <div class="col-lg-4">
          <dl class="row mb-0 ticket-meta">
            <dt class="col-sm-5">Priority</dt><dd class="col-sm-7">${priorityBadge(ticket.priority)}</dd>
            <dt class="col-sm-5">Status</dt><dd class="col-sm-7">${statusBadge(ticket.status)}</dd>
            <dt class="col-sm-5">Due date</dt><dd class="col-sm-7">${dueDate}</dd>
            <dt class="col-sm-5">Created</dt><dd class="col-sm-7">${escapeHtml(formatDate(ticket.created_at))}</dd>
            <dt class="col-sm-5">Created by</dt><dd class="col-sm-7">${createdBy}</dd>
            <dt class="col-sm-5">Assigned admin</dt><dd class="col-sm-7">${escapeHtml(ticket.assigned_admin?.username || "Unassigned")}</dd>
          </dl>
        </div>
      </div>
      <div id="status-actions" class="border-top mt-4 pt-4"></div>
    </section>`;

  document.querySelector("#remark-form").classList.toggle("d-none", ticket.status === "closed");
  document.querySelector("#edit-ticket-button")?.addEventListener("click", openEditModal);
  document.querySelector("#extend-due-date-button-trigger")?.addEventListener("click", () => extendModal.show());
  document.querySelector("#upload-image-button-trigger")?.addEventListener("click", () => uploadModal.show());
  renderStatusActions(ticket);
}

function renderStatusActions(ticket) {
  const nextStatuses = {
    open: [{ value: "in_progress", label: "In progress" }, { value: "resolved", label: "Resolved" }],
    in_progress: [{ value: "open", label: "Open" }, { value: "resolved", label: "Resolved" }],
    resolved: [{ value: "closed", label: "Close" }, { value: "in_progress", label: "Reopen" }],
    closed: [],
  }[ticket.status] || [];
  const container = document.querySelector("#status-actions");
  if (!nextStatuses.length) {
    container.innerHTML = "";
    return;
  }
  container.innerHTML = `<div class="d-flex align-items-center flex-wrap gap-2"><span class="app-muted me-2">Change status:</span>${nextStatuses.map((item) => `<button class="btn btn-sm ${item.value === "closed" ? "btn-danger" : "btn-outline-primary"}" type="button" data-next-status="${item.value}">${item.label}</button>`).join("")}</div>`;
  container.querySelectorAll("[data-next-status]").forEach((button) => {
    button.addEventListener("click", () => changeStatus(button.dataset.nextStatus, button.textContent));
  });
}

async function changeStatus(status, label) {
  const closing = status === "closed";
  const confirmed = await confirmAction({
    title: `${closing ? "Close" : "Change"} ticket?`,
    text: closing ? "Closing this ticket cannot be undone." : `Change the ticket status to ${label}?`,
    confirmText: closing ? "Close ticket" : "Change status",
  });
  if (!confirmed) return;
  try {
    await TicketAPI.changeStatus(ticketId, status);
    notify.success("Ticket status updated.");
    await reloadAll();
  } catch (error) {
    handleApiError(error);
  }
}

function renderRemarks(response) {
  const list = document.querySelector("#remarks-list");
  const empty = document.querySelector("#remarks-empty");
  list.innerHTML = "";
  empty.classList.toggle("d-none", response.items.length > 0);
  response.items.forEach((item) => {
    const own = item.user_id === state.user.id;
    const article = document.createElement("article");
    article.className = `remark-bubble ${own ? "remark-own" : "remark-admin"}`;
    article.innerHTML = `<div class="d-flex align-items-center gap-2 mb-2"><strong>${escapeHtml(item.user.username)}</strong>${roleBadge(item.user.role)}<time class="small app-muted ms-auto" datetime="${escapeHtml(item.created_at)}">${escapeHtml(formatDate(item.created_at))}</time></div><p class="mb-0">${escapeHtml(item.remark)}</p>`;
    list.appendChild(article);
  });
  renderPagination("#remarks-pagination", response, (page) => { state.remarksPage = page; loadRemarks(); });
}

async function loadRemarks() {
  try {
    renderRemarks(await RemarkAPI.getAll(ticketId, state.remarksPage, PAGE_SIZE));
  } catch (error) {
    if (isNotFound(error)) goBackWithError("Ticket not found.");
    else handleApiError(error);
  }
}

function historyLabel(value) {
  return value ? String(value).replaceAll("_", " ") : "—";
}

function renderHistory(response) {
  const list = document.querySelector("#history-list");
  const empty = document.querySelector("#history-empty");
  list.innerHTML = "";
  empty.classList.toggle("d-none", response.items.length > 0);
  response.items.forEach((item) => {
    const row = document.createElement("tr");
    row.innerHTML = `<td class="text-nowrap">${escapeHtml(formatDate(item.created_at))}</td><td>${escapeHtml(item.changed_by.username)} ${roleBadge(item.changed_by.role)}</td><td>${escapeHtml(historyLabel(item.action))}</td><td>${escapeHtml(historyLabel(item.field_name))}</td><td>${escapeHtml(item.previous_value ?? "—")}</td><td>${escapeHtml(item.new_value ?? "—")}</td>`;
    list.appendChild(row);
  });
  renderPagination("#history-pagination", response, (page) => { state.historyPage = page; loadHistory(); });
}

async function loadHistory() {
  try {
    renderHistory(await HistoryAPI.getByTicket(ticketId, state.historyPage, PAGE_SIZE));
  } catch (error) {
    if (isNotFound(error)) goBackWithError("Ticket not found.");
    else handleApiError(error);
  }
}

function openEditModal() {
  document.querySelector("#edit-title").value = state.ticket.title;
  document.querySelector("#edit-description").value = state.ticket.description || "";
  document.querySelector("#edit-priority").value = state.ticket.priority;
  editModal.show();
}

async function saveTicket() {
  setButtonLoading("#save-ticket-button", true);
  try {
    state.ticket = await TicketAPI.update(ticketId, {
      title: document.querySelector("#edit-title").value.trim(),
      description: document.querySelector("#edit-description").value.trim() || null,
      priority: document.querySelector("#edit-priority").value,
    });
    editModal.hide();
    notify.success("Ticket updated successfully.");
    await reloadAll();
  } catch (error) {
    handleApiError(error);
  } finally {
    setButtonLoading("#save-ticket-button", false);
  }
}

async function extendDueDate() {
  setButtonLoading("#extend-due-date-button", true);
  try {
    state.ticket = await TicketAPI.extendDueDate(ticketId, Number(document.querySelector("#extra-days").value), document.querySelector("#extend-reason").value.trim());
    document.querySelector("#extend-due-date-form").reset();
    extendModal.hide();
    notify.success("Due date extended successfully.");
    await reloadAll();
  } catch (error) {
    handleApiError(error);
  } finally {
    setButtonLoading("#extend-due-date-button", false);
  }
}

function validateImage(file) {
  if (!file || !["image/jpeg", "image/png"].includes(file.type) || file.size > 2 * 1024 * 1024) {
    notify.error("Please choose a JPG or PNG image up to 2 MB.");
    return false;
  }
  return true;
}

async function uploadImage() {
  const file = document.querySelector("#detail-image").files[0];
  if (!validateImage(file)) return;
  setButtonLoading("#upload-image-button", true);
  try {
    state.ticket = await TicketAPI.uploadImage(ticketId, file);
    document.querySelector("#upload-image-form").reset();
    uploadModal.hide();
    notify.success("Image uploaded successfully.");
    await reloadAll();
  } catch (error) {
    handleApiError(error);
  } finally {
    setButtonLoading("#upload-image-button", false);
  }
}

async function addRemark() {
  setButtonLoading("#add-remark-button", true);
  try {
    await RemarkAPI.add(ticketId, document.querySelector("#remark-text").value.trim());
    document.querySelector("#remark-form").reset();
    state.remarksPage = 1;
    await loadRemarks();
    notify.success("Remark added successfully.");
  } catch (error) {
    handleApiError(error);
  } finally {
    setButtonLoading("#add-remark-button", false);
  }
}

async function reloadAll() {
  try {
    state.ticket = await TicketAPI.getById(ticketId);
    renderDetails(state.ticket);
    await Promise.all([loadRemarks(), loadHistory()]);
  } catch (error) {
    if (isNotFound(error)) goBackWithError("Ticket not found.");
    else handleApiError(error);
  }
}

async function init() {
  const user = await requireRole("admin");
  if (!user) return;
  state.user = user;
  renderNavbar("#navbar", user);
  if (!Number.isInteger(ticketId) || ticketId <= 0) {
    goBackWithError("Invalid ticket.");
    return;
  }

  initValidation("#edit-ticket-form", { title: { required: true, minlength: 3, maxlength: 100 }, description: { maxlength: 255 } }, { title: { required: "Title is required.", minlength: "Enter at least 3 characters." } }, saveTicket);
  initValidation("#extend-due-date-form", { extra_days: { required: true, min: 1, max: 30 }, reason: { required: true, minlength: 5, maxlength: 2000 } }, { extra_days: { required: "Enter the number of days.", min: "Enter at least 1 day.", max: "Enter no more than 30 days." }, reason: { required: "Reason is required.", minlength: "Enter at least 5 characters." } }, extendDueDate);
  initValidation("#remark-form", { remark: { required: true, minlength: 1, maxlength: 2000 } }, { remark: { required: "Remark is required.", maxlength: "Remark cannot exceed 2000 characters." } }, addRemark);
  document.querySelector("#upload-image-form").addEventListener("submit", (event) => { event.preventDefault(); uploadImage(); });
  await reloadAll();
}

init();
