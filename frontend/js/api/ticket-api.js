import BaseAPI from "./base-api.js";

export class TicketService {
  static create(data) {
    return BaseAPI.post("/tickets", data);
  }

  static getMine(page, size, filters = {}) {
    const params = { page, size };
    if (filters.status) params.status = filters.status;
    if (filters.overdue !== undefined && filters.overdue !== null && filters.overdue !== "") {
      params.overdue = filters.overdue;
    }
    if (filters.ticket_number) params.ticket_number = filters.ticket_number;
    return BaseAPI.get("/tickets/my", params);
  }
  static getAll(page, size, filters = {}) {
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
    return BaseAPI.get("/tickets/unread-count");
  }

  static getById(id) {
    return BaseAPI.get(`/tickets/${id}`);
  }

  static markSeen(id) {
    return BaseAPI.post(`/tickets/${id}/seen`);
  }
  static update(id, data) {
    return BaseAPI.patch(`/tickets/${id}`, data);
  }

  static updateMine(id, data) {
    return BaseAPI.patch(`/tickets/my/${id}`, data);
  }

  static changeStatus(id, status) {
    return BaseAPI.patch(`/tickets/${id}/status`, { status });
  }

  static extendDueDate(id, extra_days, reason) {
    return BaseAPI.post(`/tickets/${id}/extend-due-date`, { extra_days, reason });
  }

  static uploadImage(id, file) {
    const formData = new FormData();
    formData.append("file", file);
    return BaseAPI.postForm(`/tickets/${id}/image`, formData);
  }

  static deleteImage(id) {
    return BaseAPI.delete(`/tickets/${id}/image`);
  }
}
export const TicketAPI = TicketService;
