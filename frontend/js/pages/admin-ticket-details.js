import { HistoryAPI } from "../api/history-api.js";
import { RemarkAPI } from "../api/remark-api.js";
import { TicketAPI } from "../api/ticket-api.js";
import { requireRole } from "../auth.js";
import { refreshUnreadCount, renderNavbar } from "../components/navbar.js";
import { formatStatusLabel, priorityBadge, roleBadge, statusBadge } from "../components/badges.js";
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
  resetModalFormsOnClose,
} from "../utils.js";

const ticketId = Number(new URLSearchParams(window.location.search).get("id"));
const state = { ticket: null, user: null, remarksPage: 1, remarksTotal: 0, historyPage: 1 };
const MAX_TOTAL_EXTENSION_DAYS = 30;
const editModal = new window.bootstrap.Modal(document.querySelector("#edit-ticket-modal"));
const extendModal = new window.bootstrap.Modal(document.querySelector("#extend-due-date-modal"));

function isNotFound(error) {
  // Checks whether an API error indicates a missing ticket.
  return error?.response?.status === 404;
}

function goBackWithError(message) {
  // Shows an error and returns to the administrator ticket list.
  notify.error(message);
  window.setTimeout(() => { window.location.href = "/admin/tickets.html"; }, 300);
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

function renderDetails(ticket) {
  // Renders administrator ticket details and actions.
  const image = ticket.image_url
    ? `<a class="screenshot-link" href="${escapeHtml(getImageUrl(ticket.image_url))}" target="_blank" rel="noopener noreferrer" aria-label="View full-size screenshot"><img class="ticket-image" src="${escapeHtml(getImageUrl(ticket.image_url))}" alt="Screenshot for ${escapeHtml(ticket.ticket_number)}" /><span class="screenshot-hint">Click to view full size</span></a>`
    : `<div class="screenshot-placeholder"><i class="bi bi-image" aria-hidden="true"></i><span>No screenshot attached</span></div>`;
  const canEdit = ["open", "in_progress"].includes(ticket.status);
  const canUpload = canEdit && !ticket.image_url;
  const createdBy = `${escapeHtml(ticket.created_by?.username || "Unknown user")}${ticket.creator_active ? "" : ' <span class="badge text-bg-secondary">Deactivated</span>'}`;
  const assignedAdmin = escapeHtml(ticket.assigned_admin?.username || "Unassigned");
  const activeStep = ["open", "in_progress", "resolved", "closed"].indexOf(ticket.status);
  const steps = [
    ["open", "Open"],
    ["in_progress", "In progress"],
    ["resolved", "Resolved"],
    ["closed", "Closed"],
  ];

  document.querySelector("#ticket-details").innerHTML = `
    <section class="app-card ticket-header-card p-4 mb-3">
      <a class="ticket-back-link" href="/admin/tickets.html"><i class="bi bi-arrow-left me-2" aria-hidden="true"></i>Back to Tickets</a>
      <div class="d-flex flex-wrap align-items-start justify-content-between gap-3">
        <div class="ticket-title-block">
          <div class="d-flex flex-wrap align-items-center gap-2 mb-2">
            <span class="ticket-number">${escapeHtml(ticket.ticket_number)}</span>
            ${priorityBadge(ticket.priority)}${statusBadge(ticket.status)}
          </div>
          <h1 class="h2 mb-0">${escapeHtml(ticket.title)}</h1>
        </div>
        <div class="d-flex flex-wrap gap-2 ticket-header-actions">
          ${canEdit ? '<button class="btn btn-outline-primary" id="edit-ticket-button" type="button"><i class="bi bi-pencil me-2" aria-hidden="true"></i>Edit</button><button class="btn btn-outline-primary" id="extend-due-date-button-trigger" type="button"><i class="bi bi-calendar-plus me-2" aria-hidden="true"></i>Extend due date</button>' : ""}
        </div>
      </div>
    </section>
    <section class="app-card status-panel p-3 p-md-4 mb-4" aria-label="Ticket status">
      <div class="status-panel-content">
        <ol class="ticket-stepper">
          ${steps.map(([value, label], index) => `<li class="ticket-step ${index < activeStep ? "is-complete" : ""} ${index === activeStep ? "is-current" : ""}" ${index === activeStep ? 'aria-current="step"' : ""}><span class="step-indicator">${index < activeStep ? '<i class="bi bi-check-lg" aria-hidden="true"></i>' : index + 1}</span><span>${label}</span></li>`).join("")}
        </ol>
        <div id="status-actions" class="status-actions"></div>
      </div>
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
  document.querySelector("#extend-due-date-button-trigger")?.addEventListener("click", () => {
    updateExtensionDaysLimit();
    extendModal.show();
  });
  renderStatusActions(ticket);
  updateExtensionDaysLimit();
}

function updateExtensionDaysLimit() {
  // Updates the due-date extension input limit and hint.
  const remaining = Math.max(
    0,
    MAX_TOTAL_EXTENSION_DAYS - (state.ticket?.extended_days || 0),
  );
  const input = document.querySelector("#extra-days");
  const button = document.querySelector("#extend-due-date-button");
  const remainingLabel = document.querySelector("#extension-days-remaining");
  input.max = String(remaining);
  remainingLabel.textContent = `${remaining} extension day${remaining === 1 ? "" : "s"} remaining (30 days maximum per ticket).`;
  button.disabled = remaining === 0;

  const validator = window.jQuery("#extend-due-date-form").data("validator");
  if (validator) {
    validator.settings.rules.extra_days.max = remaining;
    validator.settings.messages.extra_days.max = remaining === 0
      ? "No extension days remain for this ticket."
      : `You can add up to ${remaining} more days.`;
  }
}

function renderStatusActions(ticket) {
  // Renders status transition buttons for the ticket.
  const nextStatuses = {
    open: [{ value: "in_progress", label: "Mark as in progress" }, { value: "resolved", label: "Mark as resolved" }],
    in_progress: [{ value: "open", label: "Reopen ticket" }, { value: "resolved", label: "Mark as resolved" }],
    resolved: [{ value: "closed", label: "Close ticket" }, { value: "in_progress", label: "Reopen ticket" }],
    closed: [],
  }[ticket.status] || [];
  const container = document.querySelector("#status-actions");
  if (!nextStatuses.length) {
    container.innerHTML = "";
    return;
  }
  container.innerHTML = `<div class="d-flex align-items-center flex-wrap gap-2">${nextStatuses.map((item) => `<button class="btn btn-sm ${item.value === "closed" ? "btn-danger" : "btn-outline-primary"}" type="button" data-next-status="${item.value}">${item.label}</button>`).join("")}</div>`;
  container.querySelectorAll("[data-next-status]").forEach((button) => {
    button.addEventListener("click", () => changeStatus(button.dataset.nextStatus, button.textContent));
  });
}

async function changeStatus(status, label) {
  // Confirms and applies a ticket status transition.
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
  renderPagination("#remarks-pagination", response, (page) => { state.remarksPage = page; loadRemarks(); });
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

function historyLabel(value) {
  // Converts a history value into a readable label.
  if (!value) return "—";
  const label = String(value).replaceAll("_", " ");
  return label.charAt(0).toUpperCase() + label.slice(1);
}

function historyValue(fieldName, action, value) {
  // Formats a history field value for display.
  if (value === null || value === undefined) return "—";
  if (fieldName === "status") return formatStatusLabel(String(value));
  if (fieldName === "image_path" || action === "image_uploaded") {
    return "Image uploaded";
  }
  return String(value);
}

function renderHistory(response) {
  // Renders ticket history and its pagination controls.
  const list = document.querySelector("#history-list");
  const empty = document.querySelector("#history-empty");
  list.innerHTML = "";
  empty.classList.toggle("d-none", response.items.length > 0);
  response.items.forEach((item) => {
    const entry = document.createElement("tr");
    const imageUpload = item.action === "image_uploaded" || item.field_name === "image_path";
    const change = imageUpload
      ? "Image uploaded"
      : `${historyLabel(item.action)}: ${historyLabel(item.field_name)}`;
    entry.innerHTML = `<td><div class="history-user"><strong>${escapeHtml(item.changed_by.username)}</strong>${roleBadge(item.changed_by.role)}</div></td><td>${escapeHtml(change)}</td><td>${escapeHtml(historyValue(item.field_name, item.action, item.previous_value))}</td><td>${escapeHtml(historyValue(item.field_name, item.action, item.new_value))}</td><td><time datetime="${escapeHtml(item.created_at)}">${escapeHtml(formatDate(item.created_at))}</time></td>`;
    list.appendChild(entry);
  });
  renderPagination("#history-pagination", response, (page) => { state.historyPage = page; loadHistory(); });
}

async function loadHistory() {
  // Loads one paginated page of ticket history.
  try {
    renderHistory(await HistoryAPI.getByTicket(ticketId, state.historyPage, PAGE_SIZE));
  } catch (error) {
    if (isNotFound(error)) goBackWithError("Ticket not found.");
    else handleApiError(error);
  }
}

function openEditModal() {
  // Opens the administrator ticket edit form.
  document.querySelector("#edit-title").value = state.ticket.title;
  document.querySelector("#edit-description").value = state.ticket.description || "";
  document.querySelector("#edit-priority").value = state.ticket.priority;
  editModal.show();
}

async function saveTicket() {
  // Saves administrator ticket changes and reloads details.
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
  // Extends the ticket due date and reloads details.
  setButtonLoading("#extend-due-date-button", true);
  try {
    state.ticket = await TicketAPI.extendDueDate(ticketId, Number(document.querySelector("#extra-days").value), document.querySelector("#extend-reason").value.trim());
    document.querySelector("#extend-due-date-form").reset();
    extendModal.hide();
    notify.success("Due date extended successfully.");
    await reloadAll();
  } catch (error) {
    if (
      error?.response?.status === 409
      && error.response.data?.detail
        === "A ticket can be extended by no more than 30 days in total"
    ) {
      window.jQuery("#extend-due-date-form")
        .validate()
        .showErrors({ extra_days: error.response.data.detail });
    } else {
      handleApiError(error);
    }
  } finally {
    setButtonLoading("#extend-due-date-button", false);
    updateExtensionDaysLimit();
  }
}

async function addRemark() {
  // Adds a remark to the administrator ticket.
  setButtonLoading("#add-remark-button", true);
  try {
    await RemarkAPI.add(ticketId, document.querySelector("#remark-text").value.trim());
    document.querySelector("#remark-form").reset();
    updateRemarkCount();
    state.remarksPage = Math.max(1, Math.ceil((state.remarksTotal + 1) / PAGE_SIZE));
    await loadRemarks(true);
    notify.success(`Remark sent to ${state.ticket.created_by?.username || "employee"}`);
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

async function reloadAll() {
  // Reloads ticket details, remarks, and history.
  try {
    state.ticket = await TicketAPI.getById(ticketId);
    renderDetails(state.ticket);
    state.historyPage = 1;
    await Promise.all([loadRemarks(), loadHistory()]);
  } catch (error) {
    if (isNotFound(error)) goBackWithError("Ticket not found.");
    else handleApiError(error);
  }
}

class AdminTicketDetailsPage {
  static async init() {
  // Initializes administrator ticket-detail controls and data.
  const user = await requireRole("admin");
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
      title: { required: true, minlength: 3, maxlength: 150, titleFormat: true },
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
    "#extend-due-date-form",
    {
      extra_days: { required: true, digits: true, min: 1, max: 30 },
      reason: {
        required: true,
        minlength: 5,
        maxlength: 2000,
        containsThreeLetters: true,
      },
    },
    {
      extra_days: {
        required: "Enter the number of whole days.",
        digits: "Enter a whole number of days.",
        min: "Enter at least 1 day.",
        max: "You can add up to 30 days.",
      },
      reason: {
        required: "A reason is required.",
        minlength: "Enter at least 5 characters.",
        maxlength: "Reason cannot exceed 2000 characters.",
        containsThreeLetters: "Reason must contain at least 3 letters.",
      },
    },
    extendDueDate,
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
  ["#edit-ticket-modal", "#extend-due-date-modal"].forEach(resetModalFormsOnClose);
  document.querySelector("#remark-text").addEventListener("input", updateRemarkCount);
  updateRemarkCount();
  await reloadAll();
  if (state.ticket) await markTicketSeen();
  }
}

AdminTicketDetailsPage.init();
