import BaseAPI from "./base-api.js";

export class HistoryService {
  static getByTicket(ticketId, page, size) {
    // Retrieves one paginated ticket-history page.
    return BaseAPI.get(`/tickets/${ticketId}/history`, { page, size });
  }
}
export const HistoryAPI = HistoryService;
