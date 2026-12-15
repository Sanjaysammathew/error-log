import { AuthAPI } from "../api/auth-api.js";
import { clearSession, getToken, redirectByRole, saveToken } from "../auth.js";
import {
  getErrorMessage,
  initValidation,
  notify,
  setButtonLoading,
} from "../utils.js";

const pageContent = document.querySelector("#page-content");
const loginForm = "#login-form";
const loginButton = "#login-button";

function showPage() {
  // Reveals the login page after session checks finish.
  pageContent?.classList.remove("d-none");
}

async function redirectAuthenticatedUser() {
  // Redirects an already authenticated user to their dashboard.
  if (!getToken()) {
    showPage();
    return;
  }

  try {
    const user = await AuthAPI.me();
    redirectByRole(user);
  } catch {
    clearSession();
    showPage();
  }
}

async function handleLogin() {
  // Submits login credentials and starts the authenticated session.
  setButtonLoading(loginButton, true);

  try {
    const username = document.querySelector("#username").value.trim();
    const password = document.querySelector("#password").value;
    const tokenResponse = await AuthAPI.login(username, password);
    saveToken(tokenResponse.access_token);
    const user = await AuthAPI.me();
    notify.success(`Welcome, ${user.username}`);
    redirectByRole(user);
  } catch (error) {
    notify.error(getErrorMessage(error));
  } finally {
    setButtonLoading(loginButton, false);
  }
}

function setupPasswordToggle() {
  // Connects the password visibility toggle to the login form.
  const toggle = document.querySelector(".password-toggle");
  const password = document.querySelector("#password");
  const icon = toggle?.querySelector("i");

  toggle?.addEventListener("click", () => {
    const isPassword = password.type === "password";
    password.type = isPassword ? "text" : "password";
    toggle.setAttribute("aria-label", isPassword ? "Hide password" : "Show password");
    toggle.setAttribute("aria-pressed", String(isPassword));
    icon.className = isPassword ? "bi bi-eye-slash" : "bi bi-eye";
  });
}

function setupValidation() {
  // Configures validation for the login form.
  initValidation(
    loginForm,
    {
      username: { required: true, containsLetter: true },
      password: { required: true },
    },
    {
      username: { required: "Username or email is required.", containsLetter: "Enter at least one letter." },
      password: { required: "Password is required." },
    },
    handleLogin,
  );
}

function showSessionExpiredMessage() {
  // Displays a message when a previous session has expired.
  if (new URLSearchParams(window.location.search).get("session") !== "expired") {
    return;
  }
  showPage();
  document.querySelector("#session-expired-message")?.classList.remove("d-none");
  window.history.replaceState(
    null,
    "",
    `${window.location.pathname}${window.location.hash}`,
  );
}

class LandingPage {
  static initialize() {
  // Initializes the login page and its authentication controls.
    setupPasswordToggle();
    setupValidation();
    showSessionExpiredMessage();
    redirectAuthenticatedUser();
  }
}

LandingPage.initialize();
