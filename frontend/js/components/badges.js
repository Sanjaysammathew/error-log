import { escapeHtml } from "../utils.js";

const badge = (label, color) => `<span class="badge text-bg-${color}">${label}</span>`;

export class BadgeComponent {
  static formatStatusLabel(status) {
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

  static statusBadge(status) { return (
  `<span class="badge status-badge status-${escapeHtml(status || "unknown")}">${BadgeComponent.formatStatusLabel(status)}</span>`
  ); }
  static priorityBadge(priority) { return (
  `<span class="badge priority-badge priority-${escapeHtml(priority || "unknown")}">${BadgeComponent.formatPriorityLabel(priority)}</span>`
  ); }
  static roleBadge(role) { return badge(escapeHtml(role || "Unknown"), role === "admin" ? "danger" : "primary"); }
  static activeBadge(active) { return badge(active ? "Active" : "Inactive", active ? "success" : "secondary"); }
  static overdueBadge(overdue) { return overdue ? badge("Overdue", "danger") : badge("On track", "success"); }
}
export const formatStatusLabel = BadgeComponent.formatStatusLabel.bind(BadgeComponent);
export const formatPriorityLabel = BadgeComponent.formatPriorityLabel.bind(BadgeComponent);
export const statusBadge = BadgeComponent.statusBadge.bind(BadgeComponent);
export const priorityBadge = BadgeComponent.priorityBadge.bind(BadgeComponent);
export const roleBadge = BadgeComponent.roleBadge.bind(BadgeComponent);
export const activeBadge = BadgeComponent.activeBadge.bind(BadgeComponent);
export const overdueBadge = BadgeComponent.overdueBadge.bind(BadgeComponent);
