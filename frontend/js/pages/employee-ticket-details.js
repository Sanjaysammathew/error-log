import { RemarkAPI } from "../api/remark-api.js";
import { TicketAPI } from "../api/ticket-api.js";
import { requireRole } from "../auth.js";
import { refreshUnreadCount, renderNavbar } from "../components/navbar.js";
import { priorityBadge, roleBadge, statusBadge } from "../components/badges.js";
import { renderPagination } from "../components/pagination.js";
import { PAGE_SIZE } from "../config.js";
import {
  escapeHtml,
  formatDate,
  getImageUrl,
  handleApiError,
  initValidation,
  notify,
  confirmAction,
  setButtonLoading,
  resetModalFormsOnClose,
} from "../utils.js";

const ticketId = Number(new URLSearchParams(window.location.search).get("id"));
const state = { ticket: null, remarksPage: 1, remarksTotal: 0, user: null };
const editModal = new window.bootstrap.Modal(document.querySelector("#edit-ticket-modal"));
const uploadModal = new window.bootstrap.Modal(document.querySelector("#upload-image-modal"));

function goBackWithError(message) {
  // Shows an error and returns to the employee ticket list.
  notify.error(message);
  window.setTimeout(() => { window.location.href = "/employee/tickets.html"; }, 300);
}

function isNotFound(error) {
  // Checks whether an API error indicates a missing ticket.
  return error?.response?.status === 404;
}

function relativeDueDate(isoDate) {
  // Builds relative due-date text and status styling.
  const dueTime = new Date(isoDate).getTime();
  if (Number.isNaN(dueTime)) return "";
  const remaining = dueTime - Date.now();
  const absolute = Math.abs(remaining);
  const isOverdue = remaining < 0;
  const days = isOverdue ? Math.floor(absolute / 86400000) : Math.ceil(absolute / 86400000);
  const hours = isOverdue ? Math.floor(absolute / 3600000) : Math.ceil(absolute / 3600000);
  const amount = days >= 1 ? `${days} day${days === 1 ? "" : "s"}` : hours >= 1 ? `${hours} hour${hours === 1 ? "" : "s"}` : "less than an hour";
  const label = isOverdue ? `Overdue by ${amount}` : `Due in ${amount}`;
  const color = isOverdue ? "overdue" : remaining <= 86400000 ? "soon" : "good";
  return `<span class="due-relative due-${color}">${label}</span>`;
}

function dueDateMarkup(ticket) {
  // Builds the ticket due-date display markup.
  if (!ticket.due_date) return "—";
  const date = escapeHtml(formatDate(ticket.due_date));
  if (["resolved", "closed"].includes(ticket.status)) return date;
  return `<span class="due-date-value">${date}</span>${relativeDueDate(ticket.due_date)}`;
}

function metadataItem(icon, label, value) {
  // Builds one ticket metadata item.
  return `<div class="metadata-item"><span class="metadata-icon"><i class="bi ${icon}" aria-hidden="true"></i></span><div><span class="metadata-label">${label}</span><div class="metadata-value">${value}</div></div></div>`;
}

function renderTicket(ticket) {
  // Renders employee ticket details and available actions.
  const canModify = ticket.status === "open";
  const canUpload = canModify && !ticket.image_url;
  const image = ticket.image_url
    ? `<div class="screenshot-with-actions"><a class="screenshot-link" href="${escapeHtml(getImageUrl(ticket.image_url))}" target="_blank" rel="noopener noreferrer" aria-label="View full-size screenshot"><img class="ticket-image" src="${escapeHtml(getImageUrl(ticket.image_url))}" alt="Screenshot for ${escapeHtml(ticket.ticket_number)}" /><span class="screenshot-hint">Click to view full size</span></a>${canModify ? '<button class="btn btn-sm btn-outline-danger" id="remove-image-button" type="button"><i class="bi bi-trash me-2" aria-hidden="true"></i>Remove image</button>' : ""}</div>`
    : `<div class="screenshot-placeholder"><i class="bi bi-image" aria-hidden="true"></i><span>No screenshot attached</span>${canUpload ? '<button class="btn btn-sm btn-outline-primary" id="upload-image-button-trigger" type="button"><i class="bi bi-upload me-2" aria-hidden="true"></i>Upload screenshot</button>' : ""}</div>`;
  const container = document.querySelector("#ticket-details");
  const activeStep = ["open", "in_progress", "resolved", "closed"].indexOf(ticket.status);
  const steps = [
    ["open", "Open"],
    ["in_progress", "In progress"],
    ["resolved", "Resolved"],
    ["closed", "Closed"],
  ];
  const createdBy = escapeHtml(ticket.created_by?.username || "Unknown user");
  const assignedAdmin = escapeHtml(ticket.assigned_admin?.username || "Unassigned");

  container.innerHTML = `
    <section class="app-card ticket-header-card p-4 mb-3">
      <a class="ticket-back-link" href="/employee/tickets.html"><i class="bi bi-arrow-left me-2" aria-hidden="true"></i>Back to My Tickets</a>
      <div class="d-flex flex-wrap align-items-start justify-content-between gap-3">
        <div class="ticket-title-block">
          <div class="d-flex flex-wrap align-items-center gap-2 mb-2">
            <span class="ticket-number">${escapeHtml(ticket.ticket_number)}</span>
            ${priorityBadge(ticket.priority)}${statusBadge(ticket.status)}
          </div>
          <h1 class="h2 mb-0">${escapeHtml(ticket.title)}</h1>
        </div>
        <div class="d-flex flex-wrap gap-2 ticket-header-actions">
          ${canModify ? '<button class="btn btn-outline-primary" id="edit-ticket-button" type="button"><i class="bi bi-pencil me-2" aria-hidden="true"></i>Edit</button>' : ""}
        </div>
      </div>
    </section>
    <section class="app-card status-panel p-3 p-md-4 mb-4" aria-label="Ticket status">
      <ol class="ticket-stepper">
        ${steps.map(([value, label], index) => `<li class="ticket-step ${index < activeStep ? "is-complete" : ""} ${index === activeStep ? "is-current" : ""}" ${index === activeStep ? 'aria-current="step"' : ""}><span class="step-indicator">${index < activeStep ? '<i class="bi bi-check-lg" aria-hidden="true"></i>' : index + 1}</span><span>${label}</span></li>`).join("")}
      </ol>
    </section>`;

  document.querySelector("#ticket-description").textContent = ticket.description || "No description provided.";
  document.querySelector("#ticket-image").innerHTML = image;
  document.querySelector("#ticket-metadata").innerHTML = [
    metadataItem("bi-calendar-event", "Due date", dueDateMarkup(ticket)),
    metadataItem("bi-clock", "Created", escapeHtml(formatDate(ticket.created_at))),
    metadataItem("bi-person", "Created by", createdBy),
    metadataItem("bi-person-badge", "Assigned admin", assignedAdmin),
  ].join("");
  document.querySelector("#remark-form").classList.toggle("d-none", ticket.status === "closed");
  document.querySelector("#edit-ticket-button")?.addEventListener("click", openEditModal);
  document.querySelector("#upload-image-button-trigger")?.addEventListener("click", () => uploadModal.show());
  document.querySelector("#remove-image-button")?.addEventListener("click", removeImage);
}

async function loadTicket() {
  // Loads the requested employee ticket.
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

function renderRemarks(response, scrollToLatest = false) {
  // Renders ticket remarks and their pagination controls.
  const list = document.querySelector("#remarks-list");
  const empty = document.querySelector("#remarks-empty");
  state.remarksTotal = response.total;
  list.innerHTML = "";
  empty.classList.toggle("d-none", response.items.length > 0);

  response.items.forEach((item) => {
    const own = item.user_id === state.user.id;
    const name = item.user.username || "Unknown user";
    const initials = name.trim().split(/\s+/).slice(0, 2).map((part) => part.charAt(0)).join("").toUpperCase();
    const article = document.createElement("article");
    article.className = `remark-bubble ${own ? "remark-own" : "remark-admin"}`;
    article.innerHTML = `<div class="remark-heading"><span class="remark-avatar" aria-hidden="true">${escapeHtml(initials)}</span><div class="remark-author"><strong>${escapeHtml(name)}</strong>${roleBadge(item.user.role)}</div><time datetime="${escapeHtml(item.created_at)}">${escapeHtml(formatDate(item.created_at))}</time></div><p class="mb-0">${escapeHtml(item.remark)}</p>`;
    list.appendChild(article);
  });
  if (scrollToLatest) {
    const behavior = window.matchMedia("(prefers-reduced-motion: reduce)").matches
      ? "auto"
      : "smooth";
    list.lastElementChild?.scrollIntoView({ behavior, block: "center" });
  }

  renderPagination("#remarks-pagination", response, (page) => {
    state.remarksPage = page;
    loadRemarks();
  });
}

async function loadRemarks(scrollToLatest = false) {
  // Loads one paginated page of ticket remarks.
  try {
    renderRemarks(
      await RemarkAPI.getAll(ticketId, state.remarksPage, PAGE_SIZE),
      scrollToLatest,
    );
  } catch (error) {
    if (isNotFound(error)) goBackWithError("Ticket not found.");
    else handleApiError(error);
  }
}

function openEditModal() {
  // Opens the employee ticket edit form with current values.
  document.querySelector("#edit-title").value = state.ticket.title;
  document.querySelector("#edit-description").value = state.ticket.description || "";
  editModal.show();
}

async function saveTicket() {
  // Saves employee ticket changes and refreshes the details.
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
  // Validates an employee image upload.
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
  // Uploads the selected ticket image.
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

async function removeImage() {
  // Confirms and removes the ticket image.
  const confirmed = await confirmAction({
    title: "Remove screenshot?",
    text: "This will permanently remove the attached image.",
    confirmText: "Remove image",
  });
  if (!confirmed) return;
  setButtonLoading("#remove-image-button", true);
  try {
    state.ticket = await TicketAPI.deleteImage(ticketId);
    renderTicket(state.ticket);
    notify.success("Image removed successfully.");
  } catch (error) {
    handleApiError(error);
  } finally {
    setButtonLoading("#remove-image-button", false);
  }
}

async function addRemark() {
  // Adds a remark to the employee ticket.
  setButtonLoading("#add-remark-button", true);
  try {
    await RemarkAPI.add(ticketId, document.querySelector("#remark-text").value.trim());
    document.querySelector("#remark-form").reset();
    updateRemarkCount();
    state.remarksPage = Math.max(1, Math.ceil((state.remarksTotal + 1) / PAGE_SIZE));
    await loadRemarks(true);
    notify.success("Remark sent to admin");
  } catch (error) {
    handleApiError(error);
  } finally {
    setButtonLoading("#add-remark-button", false);
  }
}

async function markTicketSeen() {
  // Marks the ticket's latest activity as seen.
  try {
    await TicketAPI.markSeen(ticketId);
    await refreshUnreadCount({ force: true });
  } catch (error) {
    handleApiError(error);
  }
}

function updateRemarkCount() {
  // Updates the visible remark character count.
  document.querySelector("#remark-count").textContent = String(document.querySelector("#remark-text").value.length);
}

class EmployeeTicketDetailsPage {
  static async init() {
  // Initializes employee ticket-detail controls and data.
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
    saveTicket,
  );
  initValidation(
    "#remark-form",
    {
      remark: {
        required: true,
        minlength: 1,
        maxlength: 2000,
        containsAlphanumeric: true,
      },
    },
    {
      remark: {
        required: "Remark is required.",
        maxlength: "Remark cannot exceed 2000 characters.",
        containsAlphanumeric: "Remark must contain at least one letter or number.",
      },
    },
    addRemark,
  );
  ["#edit-ticket-modal", "#upload-image-modal"].forEach(resetModalFormsOnClose);
  document.querySelector("#remark-text").addEventListener("input", updateRemarkCount);
  updateRemarkCount();
  document.querySelector("#upload-image-form").addEventListener("submit", (event) => {
    event.preventDefault();
    uploadImage();
  });
  await loadTicket();
  if (state.ticket) await markTicketSeen();
  if (state.ticket) await loadRemarks();
  }
}

EmployeeTicketDetailsPage.init();
