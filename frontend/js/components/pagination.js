export class PaginationComponent {
  static render(container, { total = 0, page = 1, size = 10 }, onChange) {
  // Renders pagination controls for a paginated response.
  const element = typeof container === "string" ? document.querySelector(container) : container;
  if (!element) return;

  const pageCount = Math.ceil(total / size);
  element.innerHTML = "";
  element.classList.toggle("d-none", pageCount <= 1);
  if (pageCount <= 1) return;

  const item = (label, targetPage, disabled = false, active = false) => `
    <li class="page-item${disabled ? " disabled" : ""}${active ? " active" : ""}">
      <button class="page-link" type="button" data-page="${targetPage}"${disabled ? " disabled" : ""}>${label}</button>
    </li>`;
  const pageItems = pageCount <= 7
    ? Array.from({ length: pageCount }, (_, index) => index + 1)
    : [...new Set([1, page - 1, page, page + 1, pageCount])]
      .filter((pageNumber) => pageNumber >= 1 && pageNumber <= pageCount)
      .sort((left, right) => left - right);
  const numberedItems = pageItems.map((pageNumber, index) => {
    const previousPage = pageItems[index - 1];
    const separator = previousPage && pageNumber - previousPage > 1
      ? '<li class="page-item disabled" aria-hidden="true"><span class="page-link page-ellipsis">...</span></li>'
      : "";
    return `${separator}${item(pageNumber, pageNumber, false, pageNumber === page)}`;
  }).join("");

  element.innerHTML = `<ul class="pagination justify-content-center mb-0">
    ${item("Previous", page - 1, page === 1)}
    ${numberedItems}
    ${item("Next", page + 1, page === pageCount)}
  </ul>`;

  element.querySelectorAll("[data-page]").forEach((button) => {
    button.addEventListener("click", () => onChange(Number(button.dataset.page)));
  });
  }
}
export const renderPagination = PaginationComponent.render.bind(PaginationComponent);
