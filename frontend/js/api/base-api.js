import apiClient from "./api-client.js";

class BaseApiClient {
  static get(url, params) { return apiClient.get(url, { params }).then((response) => response.data); }
  static post(url, data, config) { return apiClient.post(url, data, config).then((response) => response.data); }
  static put(url, data, config) { return apiClient.put(url, data, config).then((response) => response.data); }
  static patch(url, data, config) { return apiClient.patch(url, data, config).then((response) => response.data); }
  static delete(url, data, config) { return apiClient.delete(url, { data, ...config }).then((response) => response.data); }
  static postForm(url, formData) { return apiClient.post(url, formData, { headers: { "Content-Type": undefined } }).then((response) => response.data); }
}
const get = BaseApiClient.get.bind(BaseApiClient);
const post = BaseApiClient.post.bind(BaseApiClient);
const put = BaseApiClient.put.bind(BaseApiClient);
const patch = BaseApiClient.patch.bind(BaseApiClient);
const del = BaseApiClient.delete.bind(BaseApiClient);
const postForm = BaseApiClient.postForm.bind(BaseApiClient);
const BaseAPI = BaseApiClient;

export { BaseAPI, get, post, put, patch, del, postForm };
export default BaseAPI;

export { del as delete };
