import { API_BASE_URL } from "../config.js";
import { clearSession, getToken } from "../auth.js";

const apiClient = window.axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: { "Content-Type": "application/json" },
});

// Adds the current access token to outgoing requests.
apiClient.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handles expired sessions before returning API errors.
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const isLoginRequest = error.config?.url?.replace(/^\//, "") === "auth/login";
    if (error.response?.status === 401 && !isLoginRequest) {
      clearSession();
      window.location.href = "/index.html?session=expired";
    }
    return Promise.reject(error);
  },
);

export default apiClient;
