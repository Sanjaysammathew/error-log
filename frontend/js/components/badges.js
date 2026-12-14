import { escapeHtml } from "../utils.js";

const badge = (label, color) => `<span class="badge text-bg-${color}">${label}</span>`;

export function formatStatusLabel(status) {
  const labels = {
    open: "Open",
    in_progress: "In progress",
    resolved: "Resolved",
    closed: "Closed",
  };
  return Object.prototype.hasOwnProperty.call(labels, status)
    ? labels[status]
    : escapeHtml(status || "Unknown");
}

export function formatPriorityLabel(priority) {
  const labels = {
    low: "Low",
    medium: "Medium",
    high: "High",
    critical: "Critical",
  };
  return Object.prototype.hasOwnProperty.call(labels, priority)
    ? labels[priority]
    : escapeHtml(priority || "Unknown");
}

export const statusBadge = (status) => (
  `<span class="badge status-badge status-${escapeHtml(status || "unknown")}">${formatStatusLabel(status)}</span>`
);
export const priorityBadge = (priority) => (
  `<span class="badge priority-badge priority-${escapeHtml(priority || "unknown")}">${formatPriorityLabel(priority)}</span>`
);
export const roleBadge = (role) => badge(escapeHtml(role || "Unknown"), role === "admin" ? "danger" : "primary");
export const activeBadge = (active) => badge(active ? "Active" : "Inactive", active ? "success" : "secondary");
export const overdueBadge = (overdue) => overdue ? badge("Overdue", "danger") : badge("On track", "success");
