import BaseAPI from "./base-api.js";

export class UserService {
  static create(data) {
    return BaseAPI.post("/users", data);
  }

  static getAll(page, size) {
    return BaseAPI.get("/users", { page, size });
  }

  static getById(id) {
    return BaseAPI.get(`/users/${id}`);
  }

  static update(id, data) {
    return BaseAPI.patch(`/users/${id}`, data);
  }
  static deactivate(id) {
    return BaseAPI.patch(`/users/${id}/deactivate`);
  }

  static activate(id) {
    return BaseAPI.patch(`/users/${id}/activate`);
  }
}
export const UserAPI = UserService;
