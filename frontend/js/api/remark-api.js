import BaseAPI from "./base-api.js";

export class RemarkService {
  static getAll(ticketId, page, size) {
    return BaseAPI.get(`/tickets/${ticketId}/remarks`, { page, size });
  }

  static add(ticketId, remark) {
    return BaseAPI.post(`/tickets/${ticketId}/remarks`, { remark });
  }
}
export const RemarkAPI = RemarkService;
