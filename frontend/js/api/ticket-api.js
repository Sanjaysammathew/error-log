import BaseAPI from "./base-api.js";

export const TicketAPI = {
  create(data) {
    return BaseAPI.post("/tickets", data);
  },

  getMine(page, size, overdue = false, status = "") {
    const params = { page, size, overdue };
    if (status) params.status = status;
    return BaseAPI.get("/tickets/my", params);
  },

  getAll(page, size, filters = {}) {
    const params = { page, size };
    if (filters.status) params.status = filters.status;
    if (filters.creator_active !== undefined && filters.creator_active !== null && filters.creator_active !== "") {
      params.creator_active = filters.creator_active;
    }
    if (filters.overdue !== undefined && filters.overdue !== null && filters.overdue !== "") {
      params.overdue = filters.overdue;
    }
    return BaseAPI.get("/tickets", params);
  },

  getUnreadCount() {
    return BaseAPI.get("/tickets/unread-count");
  },

  getById(id) {
    return BaseAPI.get(`/tickets/${id}`);
  },

  markSeen(id) {
    return BaseAPI.post(`/tickets/${id}/seen`);
  },

  update(id, data) {
    return BaseAPI.patch(`/tickets/${id}`, data);
  },

  updateMine(id, data) {
    return BaseAPI.patch(`/tickets/my/${id}`, data);
  },

  changeStatus(id, status) {
    return BaseAPI.patch(`/tickets/${id}/status`, { status });
  },

  extendDueDate(id, extra_days, reason) {
    return BaseAPI.post(`/tickets/${id}/extend-due-date`, { extra_days, reason });
  },

  uploadImage(id, file) {
    const formData = new FormData();
    formData.append("file", file);
    return BaseAPI.postForm(`/tickets/${id}/image`, formData);
  },

  deleteImage(id) {
    return BaseAPI.delete(`/tickets/${id}/image`);
  },
};
