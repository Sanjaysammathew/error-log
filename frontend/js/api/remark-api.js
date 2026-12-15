import BaseAPI from "./base-api.js";

export class RemarkService {
  static getAll(ticketId, page, size) {
    // Retrieves one paginated page of ticket remarks.
    return BaseAPI.get(`/tickets/${ticketId}/remarks`, { page, size });
  }

  static add(ticketId, remark) {
    // Adds a remark to a ticket.
    return BaseAPI.post(`/tickets/${ticketId}/remarks`, { remark });
  }
}
export const RemarkAPI = RemarkService;
