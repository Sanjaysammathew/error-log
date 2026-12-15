import { escapeHtml } from "../utils.js";

const badge = (label, color) => `<span class="badge text-bg-${color}">${label}</span>`;

export class BadgeComponent {
  static formatStatusLabel(status) {
  // Converts a status value into its display label.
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

  static formatPriorityLabel(priority) {
  // Converts a priority value into its display label.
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

  // Builds a status badge element.
  static statusBadge(status) { return (
  `<span class="badge status-badge status-${escapeHtml(status || "unknown")}">${BadgeComponent.formatStatusLabel(status)}</span>`
  ); }
  // Builds a priority badge element.
  static priorityBadge(priority) { return (
  `<span class="badge priority-badge priority-${escapeHtml(priority || "unknown")}">${BadgeComponent.formatPriorityLabel(priority)}</span>`
  ); }
  // Builds a role badge element.
  static roleBadge(role) { return badge(escapeHtml(role || "Unknown"), role === "admin" ? "danger" : "primary"); }
  // Builds an active or inactive badge element.
  static activeBadge(active) { return badge(active ? "Active" : "Inactive", active ? "success" : "secondary"); }
  // Builds an overdue or on-track badge element.
  static overdueBadge(overdue) { return overdue ? badge("Overdue", "danger") : badge("On track", "success"); }
}
export const formatStatusLabel = BadgeComponent.formatStatusLabel.bind(BadgeComponent);
export const formatPriorityLabel = BadgeComponent.formatPriorityLabel.bind(BadgeComponent);
export const statusBadge = BadgeComponent.statusBadge.bind(BadgeComponent);
export const priorityBadge = BadgeComponent.priorityBadge.bind(BadgeComponent);
export const roleBadge = BadgeComponent.roleBadge.bind(BadgeComponent);
export const activeBadge = BadgeComponent.activeBadge.bind(BadgeComponent);
export const overdueBadge = BadgeComponent.overdueBadge.bind(BadgeComponent);
