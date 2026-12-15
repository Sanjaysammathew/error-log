import { get } from "./api/base-api.js";
import { confirmAction } from "./utils.js";

const TOKEN_KEY = "errorlog_access_token";
let currentUser;

export class AuthSession {
  static saveToken(token) {
  // Stores the access token in session storage.
  sessionStorage.setItem(TOKEN_KEY, token);
}

  static getToken() {
  // Retrieves the current access token.
  return sessionStorage.getItem(TOKEN_KEY);
}

  static clearSession() {
  // Removes the token and cached user session.
  sessionStorage.removeItem(TOKEN_KEY);
  currentUser = undefined;
}

  static async getCurrentUser() {
  // Loads and caches the authenticated user.
  if (currentUser) return currentUser;
  currentUser = await get("/auth/me");
  return currentUser;
}

  static async requireRole(role) {
  // Verifies authentication and the required user role.
  if (!getToken()) {
    clearSession();
    window.location.href = "/index.html";
    return null;
  }

  try {
    const user = await getCurrentUser();
    if (user.role !== role) {
      clearSession();
      window.location.href = "/index.html";
      return null;
    }
    return user;
  } catch (error) {
    clearSession();
    window.location.href = error?.response?.status === 401
      ? "/index.html?session=expired"
      : "/index.html";
    return null;
  }
}

  static async logout() {
  // Confirms logout and redirects to the login page.
  const confirmed = await confirmAction({
    title: "Log out?",
    text: "You will need to log in again to continue.",
    confirmText: "Log out",
  });

  if (confirmed) {
    clearSession();
    window.location.href = "/index.html";
  }
}

  static redirectByRole(user) {
  // Redirects the user to the correct role dashboard.
  if (user?.role === "admin") {
    window.location.href = "/admin/tickets.html";
  } else if (user?.role === "employee") {
    window.location.href = "/employee/tickets.html";
  }
  }
}
export const saveToken = AuthSession.saveToken.bind(AuthSession);
export const getToken = AuthSession.getToken.bind(AuthSession);
export const clearSession = AuthSession.clearSession.bind(AuthSession);
export const getCurrentUser = AuthSession.getCurrentUser.bind(AuthSession);
export const requireRole = AuthSession.requireRole.bind(AuthSession);
export const logout = AuthSession.logout.bind(AuthSession);
export const redirectByRole = AuthSession.redirectByRole.bind(AuthSession);
