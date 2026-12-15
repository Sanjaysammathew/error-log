import { UserAPI } from "../api/user-api.js";
import { requireRole } from "../auth.js";
import { renderNavbar } from "../components/navbar.js";
import { activeBadge, roleBadge } from "../components/badges.js";
import { renderPagination } from "../components/pagination.js";
import { PAGE_SIZE } from "../config.js";
import {
  confirmAction,
  escapeHtml,
  formatDate,
  handleApiError,
  initValidation,
  notify,
  setButtonLoading,
  setTableLoading,
  resetModalFormsOnClose,
} from "../utils.js";

const state = { page: 1, editingUser: null };
const addModal = new window.bootstrap.Modal(document.querySelector("#add-employee-modal"));
const editModal = new window.bootstrap.Modal(document.querySelector("#edit-user-modal"));

function showIdentityConflict(formSelector, error) {
  // Displays a server-side username or email conflict on the form.
  if (error?.response?.status !== 409) return false;
  const message = error.response.data?.detail || "Username or email is already in use.";
  window.jQuery(formSelector)
    .validate()
    .showErrors({ username: message, email: message });
  return true;
}

function renderUsers(response) {
  // Renders the administrator user table and pagination.
  state.users = response.items;
  const activeCount = response.items.filter((user) => user.is_active).length;
  document.querySelector("#users-total").textContent = response.total;
  document.querySelector("#users-active").textContent = activeCount;
  document.querySelector("#users-inactive").textContent = response.items.length - activeCount;
  document.querySelector("#users-page").textContent = response.items.length;
  document.querySelector("#users-page-label").textContent = String(response.page).padStart(2, "0");
  const list = document.querySelector("#user-list");
  const empty = document.querySelector("#user-empty");
  setTableLoading(list, 7, false);
  empty.classList.toggle("d-none", response.items.length > 0);

  response.items.forEach((user) => {
    const row = document.createElement("tr");
    const actions = user.role === "admin"
      ? '<span class="app-muted">—</span>'
      : `<div class="d-flex justify-content-end gap-2"><button class="btn btn-sm btn-outline-primary" type="button" data-action="edit" data-id="${user.id}">Edit</button><button class="btn btn-sm ${user.is_active ? "btn-outline-danger" : "btn-outline-success"}" type="button" data-action="toggle" data-id="${user.id}">${user.is_active ? "Deactivate" : "Activate"}</button></div>`;
    row.innerHTML = `
      <td class="fw-semibold">${escapeHtml(user.username)}</td>
      <td>${escapeHtml(user.email)}</td>
      <td>${escapeHtml(user.department || "—")}</td>
      <td>${roleBadge(user.role)}</td>
      <td>${activeBadge(user.is_active)}</td>
      <td class="text-nowrap">${escapeHtml(formatDate(user.created_at))}</td>
      <td class="text-end">${actions}</td>`;
    list.appendChild(row);
  });

  list.querySelectorAll("[data-action='edit']").forEach((button) => {
    button.addEventListener("click", () => openEditModal(Number(button.dataset.id)));
  });
  list.querySelectorAll("[data-action='toggle']").forEach((button) => {
    button.addEventListener("click", () => toggleUser(Number(button.dataset.id)));
  });

  renderPagination("#user-pagination", response, (page) => {
    state.page = page;
    loadUsers();
  });
}

async function loadUsers() {
  // Loads the current administrator user page.
  const list = document.querySelector("#user-list");
  setTableLoading(list, 7, true);
  try {
    renderUsers(await UserAPI.getAll(state.page, PAGE_SIZE));
  } catch (error) {
    setTableLoading(list, 7, false);
    handleApiError(error);
  }
}

async function addEmployee() {
  // Creates an employee account from the add form.
  setButtonLoading("#add-employee-button", true);
  try {
    await UserAPI.create({
      username: document.querySelector("#new-username").value.trim(),
      email: document.querySelector("#new-email").value.trim(),
      department: document.querySelector("#new-department").value.trim() || null,
      password: document.querySelector("#new-password").value,
    });
    notify.success("Employee created successfully.");
    document.querySelector("#add-employee-form").reset();
    addModal.hide();
    state.page = 1;
    await loadUsers();
  } catch (error) {
    if (!showIdentityConflict("#add-employee-form", error)) {
      handleApiError(error);
    }
  } finally {
    setButtonLoading("#add-employee-button", false);
  }
}

function openEditModal(id) {
  // Opens the edit form for the selected user.
  const user = state.users.find((item) => item.id === id);
  if (!user) return;
  state.editingUser = user;
  document.querySelector("#edit-username").value = user.username;
  document.querySelector("#edit-email").value = user.email;
  document.querySelector("#edit-department").value = user.department || "";
  document.querySelector("#edit-password").value = "";
  editModal.show();
}

async function saveUser() {
  // Saves changes to the selected user account.
  const user = state.editingUser;
  if (!user) return;
  const username = document.querySelector("#edit-username").value.trim();
  const email = document.querySelector("#edit-email").value.trim();
  const department = document.querySelector("#edit-department").value.trim();
  const password = document.querySelector("#edit-password").value;
  const data = {};

  if (username !== user.username) data.username = username;
  if (email !== user.email) data.email = email;
  if (department !== (user.department || "")) data.department = department || null;
  if (password) data.password = password;

  if (Object.keys(data).length === 0) {
    editModal.hide();
    notify.info("No changes to save.");
    return;
  }

  setButtonLoading("#save-user-button", true);
  try {
    await UserAPI.update(user.id, data);
    notify.success("Employee updated successfully.");
    editModal.hide();
    await loadUsers();
  } catch (error) {
    if (!showIdentityConflict("#edit-user-form", error)) {
      handleApiError(error);
    }
  } finally {
    setButtonLoading("#save-user-button", false);
  }
}

async function toggleUser(id) {
  // Activates or deactivates the selected user.
  const user = state.users.find((item) => item.id === id);
  if (!user || user.role === "admin") return;
  const isDeactivating = user.is_active;
  const confirmed = await confirmAction({
    title: `${isDeactivating ? "Deactivate" : "Activate"} ${user.username}?`,
    text: isDeactivating ? "Their tickets will be kept and marked as from a deactivated user." : "This employee will be able to access the application again.",
    confirmText: isDeactivating ? "Deactivate" : "Activate",
  });
  if (!confirmed) return;

  try {
    if (isDeactivating) await UserAPI.deactivate(id);
    else await UserAPI.activate(id);
    notify.success(`Employee ${isDeactivating ? "deactivated" : "activated"} successfully.`);
    await loadUsers();
  } catch (error) {
    handleApiError(error);
  }
}

class AdminUsersPage {
  static async init() {
  // Initializes administrator user controls and data.
  const currentUser = await requireRole("admin");
  if (!currentUser) return;
  renderNavbar("#navbar", currentUser);
  resetModalFormsOnClose("#add-employee-modal");
  resetModalFormsOnClose("#edit-user-modal");
  document.querySelector("#edit-user-modal").addEventListener("hidden.bs.modal", () => {
    state.editingUser = null;
  });

  initValidation(
    "#add-employee-form",
    {
      username: { required: true, minlength: 1, maxlength: 50, usernameFormat: true },
      email: { required: true, email: true, maxlength: 100 },
      department: { departmentFormat: true },
      password: { required: true, minlength: 8, maxlength: 15, passwordFormat: true },
      confirm_password: { required: true, equalTo: "#new-password" },
    },
    {
      username: {
        required: "Username is required.",
        usernameFormat: "Use 1–50 characters: start with a letter, then use letters, numbers, periods, underscores, or spaces.",
      },
      email: { required: "Email is required.", email: "Enter a valid email address.", maxlength: "Email cannot exceed 100 characters" },
      department: { departmentFormat: "Enter a valid department." },
      password: { required: "Password is required.", minlength: "Password must be at least 8 characters.", maxlength: "Password cannot exceed 15 characters.", passwordFormat: "Password must contain at least 1 letter and 1 number." },
      confirm_password: { required: "Please confirm the password.", equalTo: "Passwords must match." },
    },
    addEmployee,
  );
  initValidation(
    "#edit-user-form",
    {
      username: { required: true, minlength: 1, maxlength: 50, usernameFormat: true },
      email: { required: true, email: true, maxlength: 100 },
      department: { departmentFormat: true },
      password: { minlength: 8, maxlength: 15, passwordFormat: true },
    },
    {
      username: {
        required: "Username is required.",
        usernameFormat: "Use 1–50 characters: start with a letter, then use letters, numbers, periods, underscores, or spaces.",
      },
      email: { required: "Email is required.", email: "Enter a valid email address.", maxlength: "Email cannot exceed 100 characters" },
      department: { departmentFormat: "Enter a valid department." },
      password: { minlength: "Password must be at least 8 characters.", maxlength: "Password cannot exceed 15 characters.", passwordFormat: "Password must contain at least 1 letter and 1 number." },
    },
    saveUser,
  );
  await loadUsers();
  }
}

AdminUsersPage.init();
