import { get } from "./api/base-api.js";
import { confirmAction } from "./utils.js";

const TOKEN_KEY = "errorlog_access_token";
let currentUser;

export function saveToken(token) {
  sessionStorage.setItem(TOKEN_KEY, token);
}

export function getToken() {
  return sessionStorage.getItem(TOKEN_KEY);
}

export function clearSession() {
  sessionStorage.removeItem(TOKEN_KEY);
  currentUser = undefined;
}

export async function getCurrentUser() {
  if (currentUser) return currentUser;
  currentUser = await get("/auth/me");
  return currentUser;
}

export async function requireRole(role) {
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

export async function logout() {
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

export function redirectByRole(user) {
  if (user?.role === "admin") {
    window.location.href = "/admin/tickets.html";
  } else if (user?.role === "employee") {
    window.location.href = "/employee/tickets.html";
  }
}
