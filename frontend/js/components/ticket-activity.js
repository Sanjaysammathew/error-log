export class TicketActivityComponent {
  static unreadActivityLabel(ticket) {
  // Returns a readable label for the latest unread activity.
  const activityBy = ticket.last_activity_by;
  const actor = activityBy?.role === "admin"
    ? "Admin"
    : activityBy?.username || "Employee";
  if (ticket.last_activity_type === "remark_added") {
    return `New remark from ${actor}`;
  }
  if (ticket.last_activity_type === "image_deleted") {
    return `Image removed by ${actor}`;
  }
  if (ticket.last_activity_type === "ticket_created") {
    return `New ticket from ${actor}`;
  }
  if (ticket.last_activity_type === "due_date_extended") {
    return `Due date extended by ${actor}`;
  }
  if (ticket.last_activity_type === "status_changed") {
    return `Status changed by ${activityBy?.role === "admin" ? "Admin" : actor}`;
  }
  return `Updated by ${actor}`;
  }
}
export const unreadActivityLabel = TicketActivityComponent.unreadActivityLabel.bind(TicketActivityComponent);
