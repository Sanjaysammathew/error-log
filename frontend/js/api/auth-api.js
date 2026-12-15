import BaseAPI from "./base-api.js";

export class AuthService {
  static login(username, password) {
    // Authenticates credentials and returns the login response.
    const formData = new URLSearchParams({ username, password });
    return BaseAPI.post("/auth/login", formData, {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });
  }

  static me() {
    // Retrieves the authenticated user's profile.
    return BaseAPI.get("/auth/me");
  }
}
export const AuthAPI = AuthService;
