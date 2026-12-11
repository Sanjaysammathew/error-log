import { API_BASE_URL } from "../config.js";
import { clearSession, getToken } from "../auth.js";
import { notify } from "../utils.js";

const apiClient = window.axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: { "Content-Type": "application/json" },
});

apiClient.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const isLoginRequest = error.config?.url?.replace(/^\//, "") === "auth/login";
    if (error.response?.status === 401 && !isLoginRequest) {
      clearSession();
      notify.warning("Session expired, please log in again");
      window.location.href = "/index.html";
    }
    return Promise.reject(error);
  },
);

export default apiClient;
