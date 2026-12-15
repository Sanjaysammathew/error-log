import BaseAPI from "./base-api.js";

export class UserService {
  static create(data) {
    // Creates a new user account.
    return BaseAPI.post("/users", data);
  }

  static getAll(page, size) {
    // Retrieves one paginated page of users.
    return BaseAPI.get("/users", { page, size });
  }

  static getById(id) {
    // Retrieves one user by identifier.
    return BaseAPI.get(`/users/${id}`);
  }

  static update(id, data) {
    // Updates editable user fields.
    return BaseAPI.patch(`/users/${id}`, data);
  }
  static deactivate(id) {
    // Deactivates a user account.
    return BaseAPI.patch(`/users/${id}/deactivate`);
  }

  static activate(id) {
    // Activates a user account.
    return BaseAPI.patch(`/users/${id}/activate`);
  }
}
export const UserAPI = UserService;
