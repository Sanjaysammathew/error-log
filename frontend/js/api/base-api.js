import apiClient from "./api-client.js";

const get = (url, params) => apiClient.get(url, { params }).then((response) => response.data);
const post = (url, data, config) => apiClient.post(url, data, config).then((response) => response.data);
const put = (url, data, config) => apiClient.put(url, data, config).then((response) => response.data);
const patch = (url, data, config) => apiClient.patch(url, data, config).then((response) => response.data);
const del = (url, data, config) => apiClient.delete(url, { data, ...config }).then((response) => response.data);
const postForm = (url, formData) => apiClient.post(url, formData, { headers: { "Content-Type": undefined } }).then((response) => response.data);

const BaseAPI = {
  get,
  post,
  put,
  patch,
  delete: del,
  postForm,
};

export { BaseAPI, get, post, put, patch, del, postForm };
export default BaseAPI;

export { del as delete };
