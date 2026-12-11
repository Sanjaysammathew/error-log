import BaseAPI from "./base-api.js";

export const UserAPI = {
  create(data) {
    return BaseAPI.post("/users", data);
  },

  getAll(page, size) {
    return BaseAPI.get("/users", { page, size });
  },

  getById(id) {
    return BaseAPI.get(`/users/${id}`);
  },

  update(id, data) {
    return BaseAPI.patch(`/users/${id}`, data);
  },

  deactivate(id) {
    return BaseAPI.patch(`/users/${id}/deactivate`);
  },

  activate(id) {
    return BaseAPI.patch(`/users/${id}/activate`);
  },
};
