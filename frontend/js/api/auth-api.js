import BaseAPI from "./base-api.js";

export class AuthService {
  static login(username, password) {
    const formData = new URLSearchParams({ username, password });
    return BaseAPI.post("/auth/login", formData, {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });
  }

  static me() {
    return BaseAPI.get("/auth/me");
  }
}
export const AuthAPI = AuthService;
