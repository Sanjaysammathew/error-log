import BaseAPI from "./base-api.js";

export const HistoryAPI = {
  getByTicket(ticketId, page, size) {
    return BaseAPI.get(`/tickets/${ticketId}/history`, { page, size });
  },
};
