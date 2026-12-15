import BaseAPI from "./base-api.js";

export class TicketService {
  static create(data) {
    // Creates a new ticket.
    return BaseAPI.post("/tickets", data);
  }

  static getMine(page, size, filters = {}) {
    // Retrieves the employee's filtered ticket page.
    const params = { page, size };
    if (filters.status) params.status = filters.status;
    if (filters.overdue !== undefined && filters.overdue !== null && filters.overdue !== "") {
      params.overdue = filters.overdue;
    }
    if (filters.ticket_number) params.ticket_number = filters.ticket_number;
    return BaseAPI.get("/tickets/my", params);
  }
  static getAll(page, size, filters = {}) {
    // Retrieves the administrator's filtered ticket page.
    const params = { page, size };
    if (filters.status) params.status = filters.status;
    if (filters.creator_active !== undefined && filters.creator_active !== null && filters.creator_active !== "") {
      params.creator_active = filters.creator_active;
    }
    if (filters.overdue !== undefined && filters.overdue !== null && filters.overdue !== "") {
      params.overdue = filters.overdue;
    }
    if (filters.ticket_number) params.ticket_number = filters.ticket_number;
    return BaseAPI.get("/tickets", params);
  }

  static getUnreadCount() {
    // Retrieves the current user's unread ticket count.
    return BaseAPI.get("/tickets/unread-count");
  }

  static getById(id) {
    // Retrieves one ticket by identifier.
    return BaseAPI.get(`/tickets/${id}`);
  }

  static markSeen(id) {
    // Marks a ticket's latest activity as seen.
    return BaseAPI.post(`/tickets/${id}/seen`);
  }
  static update(id, data) {
    // Updates administrator-editable ticket fields.
    return BaseAPI.patch(`/tickets/${id}`, data);
  }

  static updateMine(id, data) {
    // Updates employee-editable ticket fields.
    return BaseAPI.patch(`/tickets/my/${id}`, data);
  }

  static changeStatus(id, status) {
    // Changes a ticket's workflow status.
    return BaseAPI.patch(`/tickets/${id}/status`, { status });
  }

  static extendDueDate(id, extra_days, reason) {
    // Extends a ticket due date with a reason.
    return BaseAPI.post(`/tickets/${id}/extend-due-date`, { extra_days, reason });
  }

  static uploadImage(id, file) {
    // Uploads an image attachment for a ticket.
    const formData = new FormData();
    formData.append("file", file);
    return BaseAPI.postForm(`/tickets/${id}/image`, formData);
  }

  static deleteImage(id) {
    // Deletes a ticket image attachment.
    return BaseAPI.delete(`/tickets/${id}/image`);
  }
}
export const TicketAPI = TicketService;
