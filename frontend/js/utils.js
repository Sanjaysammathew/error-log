import { SERVER_URL } from "./config.js";

const toastrDefaults = {
  closeButton: true,
  progressBar: true,
  positionClass: "toast-top-right",
  timeOut: 3000,
};

if (window.toastr) {
  window.toastr.options = toastrDefaults;
}

export const notify = {
  success: (message) => window.toastr.success(message),
  error: (message) => window.toastr.error(message),
  warning: (message) => window.toastr.warning(message),
  info: (message) => window.toastr.info(message),
};

export async function confirmAction({ title, text, confirmText = "Confirm" }) {
  // Shows a confirmation dialog and returns whether the user accepted it.
  const result = await window.Swal.fire({
    title,
    text,
    icon: "question",
    showCancelButton: true,
    confirmButtonText: confirmText,
    cancelButtonText: "Cancel",
  });

  return result.isConfirmed;
}

export function getErrorMessage(error) {
  // Converts an API error response into a user-friendly message.
  if (!error?.response) {
    return "Server not reachable";
  }

  const { data, status } = error.response;
  if (status === 422 && Array.isArray(data?.detail)) {
    return data.detail
      .map((item) => {
        const location = Array.isArray(item.loc) ? item.loc.filter(Boolean).join(".") : "field";
        return `${location}: ${item.msg}`;
      })
      .join("; ");
  }

  if (typeof data?.detail === "string") {
    return data.detail;
  }

  return "Something went wrong. Please try again.";
}

export function handleApiError(error) {
  // Displays a formatted API error through the notification system.
  notify.error(getErrorMessage(error));
}

if (window.jQuery?.validator) {
  const validator = window.jQuery.validator;
  validator.addMethod(
    "containsThreeLetters",
    function (value, element) { return this.optional(element) || (value.match(/\p{L}/gu) || []).length >= 3; },
    "Enter at least 3 letters.",
  );
  validator.addMethod(
    "usernameFormat",
    function (value, element) {
      if (this.optional(element)) return true;
      const username = value.trim();
      return Array.from(username).length >= 1
        && Array.from(username).length <= 50
        && /^[\p{L}][\p{L}\p{N}._ ]*$/u.test(username)
        && !/[._ ]{2}/u.test(username);
    },
    "Use 1–50 characters: start with a letter, then use letters, numbers, periods, underscores, or spaces.",
  );
  validator.addMethod(
    "descriptionFormat",
    function (value, element) {
      const text = value.trim();
      return this.optional(element) || (text.length >= 10 && text.length <= 255 && (text.match(/\p{L}/gu) || []).length >= 3);
    },
    "Use 10–255 characters with at least 3 letters.",
  );
  validator.addMethod(
    "departmentFormat",
    function (value, element) {
      const text = value.trim();
      return this.optional(element) || (text.length >= 2 && text.length <= 100 && (text.match(/\p{L}/gu) || []).length >= 2 && /^[\p{L}\p{N} &-]+$/u.test(text));
    },
    "Use 2–100 characters, including at least 2 letters; allowed: letters, numbers, spaces, & and hyphens.",
  );
  validator.addMethod(
    "passwordFormat",
    function (value, element) {
      return this.optional(element) || (value.length >= 8 && value.length <= 128 && /\p{L}/u.test(value) && /\p{N}/u.test(value));
    },
    "Use 8–15 characters with at least 1 letter and 1 number.",
  );
  validator.addMethod(
    "containsLetter",
    function (value, element) {
      return this.optional(element) || /\p{L}/u.test(value);
    },
    "Enter at least one letter.",
  );
  validator.addMethod(
    "titleFormat",
    function (value, element) {
      if (this.optional(element)) return true;
      const title = value.trim();
      return /^[\p{L}\p{N} .,!?'"()_:;\/&@+#%-]+$/u.test(title)
        && /\p{L}/u.test(title);
    },
    "Use letters, numbers, spaces, and common punctuation, including at least one letter.",
  );
  validator.addMethod(
    "containsAlphanumeric",
    function (value, element) {
      return this.optional(element) || /[\p{L}\p{N}]/u.test(value);
    },
    "Enter at least one letter or number.",
  );
  window.jQuery.validator.setDefaults({
    errorElement: "div",
    errorClass: "invalid-feedback",
    validClass: "is-valid",
    highlight: (element) => window.jQuery(element).addClass("is-invalid").removeClass("is-valid"),
    unhighlight: (element) => window.jQuery(element).removeClass("is-invalid").addClass("is-valid"),
    errorPlacement: (error, element) => {
      if (element.parent(".input-group").length) {
        error.insertAfter(element.parent());
      } else {
        error.insertAfter(element);
      }
    },
  });
}

export function initValidation(formSelector, rules, messages, onValid) {
  // Attaches shared validation rules to a form.
  return window.jQuery(formSelector).validate({
    rules,
    messages,
    submitHandler: (form, event) => {
      event?.preventDefault();
      void onValid(form, event);
      return false;
    },
  });
}

export function resetModalFormsOnClose(modalSelector) {
  // Clears modal forms and validation state when the modal closes.
  const modal = document.querySelector(modalSelector);
  if (!modal) return;

  modal.addEventListener("hidden.bs.modal", () => {
    modal.querySelectorAll("form").forEach((form) => {
      form.reset();
      window.jQuery?.(form).data("validator")?.resetForm();
      form.querySelectorAll(".is-invalid, .is-valid").forEach((field) => {
        field.classList.remove("is-invalid", "is-valid");
      });
      form.querySelectorAll("label.error, .invalid-feedback").forEach((error) => {
        error.remove();
      });
    });
  });
}

export function formatDate(iso) {
  // Formats an ISO timestamp for display.
  if (!iso) return "—";

  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "—";

  return new Intl.DateTimeFormat("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  }).format(date);
}

export function escapeHtml(text) {
  // Escapes text before placing it in generated HTML.
  const element = document.createElement("div");
  element.textContent = text ?? "";
  return element.innerHTML;
}

export function getImageUrl(path) {
  // Builds the absolute server URL for an image path.
  if (!path) return "";
  return `${SERVER_URL}${path}`;
}

export function setButtonLoading(button, isLoading) {
  // Toggles a button's disabled loading state.
  const element = typeof button === "string" ? document.querySelector(button) : button;
  if (!element) return;

  if (isLoading) {
    element.dataset.originalContent = element.innerHTML;
    element.disabled = true;
    element.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Loading';
  } else {
    element.disabled = false;
    element.innerHTML = element.dataset.originalContent || element.innerHTML;
    delete element.dataset.originalContent;
  }
}

export function setTableLoading(container, columnCount, isLoading) {
  // Shows or clears table skeleton rows during loading.
  const element = typeof container === "string" ? document.querySelector(container) : container;
  if (!element) return;

  element.setAttribute("aria-busy", String(isLoading));
  if (!isLoading) {
    element.replaceChildren();
    return;
  }

  const cells = Array.from({ length: columnCount }, () => (
    '<td><span class="skeleton skeleton-line" aria-hidden="true"></span></td>'
  )).join("");
  element.innerHTML = Array.from({ length: 3 }, () => (
    `<tr class="table-skeleton" aria-hidden="true">${cells}</tr>`
  )).join("");
}
