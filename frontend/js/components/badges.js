import { escapeHtml } from "../utils.js";

const badge = (label, color) => `<span class="badge text-bg-${color}">${label}</span>`;

export const statusBadge = (status) => badge(escapeHtml(status || "Unknown"), { open: "primary", closed: "success", pending: "warning" }[status] || "secondary");
export const priorityBadge = (priority) => badge(escapeHtml(priority || "Unknown"), { low: "secondary", medium: "info", high: "warning", critical: "danger" }[priority] || "secondary");
export const roleBadge = (role) => badge(escapeHtml(role || "Unknown"), role === "admin" ? "danger" : "primary");
export const activeBadge = (active) => badge(active ? "Active" : "Inactive", active ? "success" : "secondary");
export const overdueBadge = (overdue) => overdue ? badge("Overdue", "danger") : badge("On track", "success");
