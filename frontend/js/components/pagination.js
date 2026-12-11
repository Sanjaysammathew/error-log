export function renderPagination(container, { total = 0, page = 1, size = 10 }, onChange) {
  const element = typeof container === "string" ? document.querySelector(container) : container;
  if (!element) return;

  const pageCount = Math.ceil(total / size);
  element.innerHTML = "";
  if (pageCount <= 1) return;

  const item = (label, targetPage, disabled = false, active = false) => `
    <li class="page-item${disabled ? " disabled" : ""}${active ? " active" : ""}">
      <button class="page-link" type="button" data-page="${targetPage}"${disabled ? " disabled" : ""}>${label}</button>
    </li>`;

  element.innerHTML = `<ul class="pagination justify-content-center mb-0">
    ${item("Previous", page - 1, page === 1)}
    ${Array.from({ length: pageCount }, (_, index) => item(index + 1, index + 1, false, index + 1 === page)).join("")}
    ${item("Next", page + 1, page === pageCount)}
  </ul>`;

  element.querySelectorAll("[data-page]").forEach((button) => {
    button.addEventListener("click", () => onChange(Number(button.dataset.page)));
  });
}
