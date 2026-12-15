import { get } from "./api/base-api.js";
import { confirmAction } from "./utils.js";

const TOKEN_KEY = "errorlog_access_token";
let currentUser;

export class AuthSession {
  static saveToken(token) {
  sessionStorage.setItem(TOKEN_KEY, token);
}

  static getToken() {
  return sessionStorage.getItem(TOKEN_KEY);
}

  static clearSession() {
  sessionStorage.removeItem(TOKEN_KEY);
  currentUser = undefined;
}

  static async getCurrentUser() {
  if (currentUser) return currentUser;
  currentUser = await get("/auth/me");
  return currentUser;
}

  static async requireRole(role) {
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
