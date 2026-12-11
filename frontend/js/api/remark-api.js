import BaseAPI from "./base-api.js";

export const RemarkAPI = {
  getAll(ticketId, page, size) {
    return BaseAPI.get(`/tickets/${ticketId}/remarks`, { page, size });
  },

  add(ticketId, remark) {
    return BaseAPI.post(`/tickets/${ticketId}/remarks`, { remark });
  },
};
