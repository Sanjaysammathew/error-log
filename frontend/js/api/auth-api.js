import BaseAPI from "./base-api.js";

export const AuthAPI = {
  login(username, password) {
    const formData = new URLSearchParams({ username, password });
    return BaseAPI.post("/auth/login", formData, {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });
  },

  me() {
    return BaseAPI.get("/auth/me");
  },
};
