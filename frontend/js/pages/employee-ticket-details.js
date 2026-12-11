import { RemarkAPI } from "../api/remark-api.js";
import { TicketAPI } from "../api/ticket-api.js";
import { requireRole } from "../auth.js";
import { renderNavbar } from "../components/navbar.js";
import { priorityBadge, roleBadge, statusBadge, overdueBadge } from "../components/badges.js";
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
} from "../utils.js";

const ticketId = Number(new URLSearchParams(window.location.search).get("id"));
const state = { ticket: null, remarksPage: 1, user: null };
const editModal = new window.bootstrap.Modal(document.querySelector("#edit-ticket-modal"));
const uploadModal = new window.bootstrap.Modal(document.querySelector("#upload-image-modal"));

function goBackWithError(message) {
  notify.error(message);
  window.setTimeout(() => { window.location.href = "/employee/tickets.html"; }, 300);
}

function isNotFound(error) {
  return error?.response?.status === 404;
}

function renderTicket(ticket) {
  const image = ticket.image_url
    ? `<a href="${escapeHtml(getImageUrl(ticket.image_url))}" target="_blank" rel="noopener noreferrer"><img class="ticket-image" src="${escapeHtml(getImageUrl(ticket.image_url))}" alt="Screenshot for ${escapeHtml(ticket.ticket_number)}" /></a>`
    : "<p class=\"app-muted mb-0\">No image</p>";
  const dueDate = ticket.due_date
    ? `${escapeHtml(formatDate(ticket.due_date))}${ticket.is_overdue ? ` ${overdueBadge(true)}` : ""}`
    : "—";
  const canEdit = ticket.status === "open";
  const canUpload = ["open", "in_progress"].includes(ticket.status) && !ticket.image_url;
  const container = document.querySelector("#ticket-details");

  container.innerHTML = `
    <section class="app-card p-4 p-md-5">
      <div class="d-flex flex-wrap align-items-start justify-content-between gap-3 mb-4">
        <div>
          <p class="eyebrow text-primary fw-semibold mb-2">${escapeHtml(ticket.ticket_number)}</p>
          <h1 class="h2 mb-0">${escapeHtml(ticket.title)}</h1>
        </div>
        <div class="d-flex gap-2">
          ${canEdit ? '<button class="btn btn-outline-primary" id="edit-ticket-button" type="button">Edit</button>' : ""}
          ${canUpload ? '<button class="btn btn-outline-primary" id="upload-image-button-trigger" type="button">Upload image</button>' : ""}
        </div>
      </div>
      <div class="row g-4">
        <div class="col-lg-8">
          <h2 class="h6 text-uppercase app-muted">Description</h2>
          <p class="ticket-description">${escapeHtml(ticket.description || "No description")}</p>
          <h2 class="h6 text-uppercase app-muted mt-4">Screenshot</h2>
          <div>${image}</div>
        </div>
        <div class="col-lg-4">
          <dl class="row mb-0 ticket-meta">
            <dt class="col-sm-5">Priority</dt><dd class="col-sm-7">${priorityBadge(escapeHtml(ticket.priority))}</dd>
            <dt class="col-sm-5">Status</dt><dd class="col-sm-7">${statusBadge(escapeHtml(ticket.status))}</dd>
            <dt class="col-sm-5">Due date</dt><dd class="col-sm-7">${dueDate}</dd>
            <dt class="col-sm-5">Created</dt><dd class="col-sm-7">${escapeHtml(formatDate(ticket.created_at))}</dd>
            <dt class="col-sm-5">Assigned admin</dt><dd class="col-sm-7">${escapeHtml(ticket.assigned_admin?.username || "Unassigned")}</dd>
          </dl>
        </div>
      </div>
    </section>`;

  document.querySelector("#remark-form").classList.toggle("d-none", ticket.status === "closed");
  document.querySelector("#edit-ticket-button")?.addEventListener("click", openEditModal);
  document.querySelector("#upload-image-button-trigger")?.addEventListener("click", () => uploadModal.show());
}

async function loadTicket() {
  try {
    state.ticket = await TicketAPI.getById(ticketId);
    renderTicket(state.ticket);
  } catch (error) {
    if (isNotFound(error)) goBackWithError("Ticket not found.");
    else {
      handleApiError(error);
      window.setTimeout(() => { window.location.href = "/employee/tickets.html"; }, 300);
    }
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
    article.innerHTML = `
      <div class="d-flex align-items-center gap-2 mb-2">
        <strong>${escapeHtml(item.user.username)}</strong>
        ${roleBadge(escapeHtml(item.user.role))}
        <time class="small app-muted ms-auto" datetime="${escapeHtml(item.created_at)}">${escapeHtml(formatDate(item.created_at))}</time>
      </div>
      <p class="mb-0">${escapeHtml(item.remark)}</p>`;
    list.appendChild(article);
  });

  renderPagination("#remarks-pagination", response, (page) => {
    state.remarksPage = page;
    loadRemarks();
  });
}

async function loadRemarks() {
  try {
    renderRemarks(await RemarkAPI.getAll(ticketId, state.remarksPage, PAGE_SIZE));
  } catch (error) {
    if (isNotFound(error)) goBackWithError("Ticket not found.");
    else handleApiError(error);
  }
}

function openEditModal() {
  document.querySelector("#edit-title").value = state.ticket.title;
  document.querySelector("#edit-description").value = state.ticket.description || "";
  editModal.show();
}

async function saveTicket() {
  setButtonLoading("#save-ticket-button", true);
  try {
    state.ticket = await TicketAPI.updateMine(ticketId, {
      title: document.querySelector("#edit-title").value.trim(),
      description: document.querySelector("#edit-description").value.trim() || null,
    });
    editModal.hide();
    renderTicket(state.ticket);
    notify.success("Ticket updated successfully.");
  } catch (error) {
    handleApiError(error);
  } finally {
    setButtonLoading("#save-ticket-button", false);
  }
}

function validateImage(file) {
  if (!file) {
    notify.error("Please choose an image.");
    return false;
  }
  if (!["image/jpeg", "image/png"].includes(file.type) || file.size > 2 * 1024 * 1024) {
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
    uploadModal.hide();
    document.querySelector("#upload-image-form").reset();
    renderTicket(state.ticket);
    notify.success("Image uploaded successfully.");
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

async function init() {
  const user = await requireRole("employee");
  if (!user) return;
  state.user = user;
  renderNavbar("#navbar", user);

  if (!Number.isInteger(ticketId) || ticketId <= 0) {
    goBackWithError("Invalid ticket.");
    return;
  }

  initValidation(
    "#edit-ticket-form",
    {
      title: { required: true, minlength: 3, maxlength: 100 },
      description: { maxlength: 255 },
    },
    {
      title: { required: "Title is required.", minlength: "Enter at least 3 characters." },
    },
    saveTicket,
  );
  initValidation(
    "#remark-form",
    { remark: { required: true, minlength: 1, maxlength: 2000 } },
    { remark: { required: "Remark is required.", maxlength: "Remark cannot exceed 2000 characters." } },
    addRemark,
  );
  document.querySelector("#upload-image-form").addEventListener("submit", (event) => {
    event.preventDefault();
    uploadImage();
  });
  await loadTicket();
  if (state.ticket) await loadRemarks();
}

init();
