import { apiRequest } from "./api.js";
import { mountShell } from "./shell.js";
import { createBookCard, createSkeletonCard } from "./ui.js";

const grid = document.querySelector("[data-books]");
const empty = document.querySelector("[data-empty]");
const errorPanel = document.querySelector("[data-error]");
const errorMessage = document.querySelector("[data-error-message]");
const count = document.querySelector("[data-book-count]");
const search = document.querySelector("#book-search");
const availability = document.querySelector("#availability-filter");
const authorFilter = document.querySelector("#author-filter");
const pagination = document.querySelector("[data-pagination]");
const previousPage = document.querySelector("[data-page-previous]");
const nextPage = document.querySelector("[data-page-next]");
const pageLabel = document.querySelector("[data-page-label]");
const pageSize = 12;
let page = 1;
let searchTimer;

function updatePagination(result) {
  pagination.hidden = result.pages <= 1;
  previousPage.disabled = result.page <= 1;
  nextPage.disabled = result.page >= result.pages;
  pageLabel.textContent = `صفحهٔ ${new Intl.NumberFormat("fa-IR").format(result.page)} از ${new Intl.NumberFormat("fa-IR").format(result.pages)}`;
}

async function loadBooks() {
  errorPanel.hidden = true;
  empty.hidden = true;
  grid.setAttribute("aria-busy", "true");
  grid.replaceChildren(...Array.from({ length: 8 }, createSkeletonCard));
  count.textContent = "در حال دریافت فهرست کتاب‌ها…";
  const params = new URLSearchParams({ page: String(page), page_size: String(pageSize) });
  const query = search.value.trim();
  if (query) params.set("q", query);
  if (availability.value !== "all") params.set("is_available", String(availability.value === "available"));
  if (authorFilter.value !== "all") params.set("author_id", authorFilter.value);

  try {
    const result = await apiRequest(`/api/books/?${params}`);
    grid.replaceChildren(...result.items.map(createBookCard));
    const first = result.total ? (result.page - 1) * result.page_size + 1 : 0;
    const last = Math.min(result.page * result.page_size, result.total);
    count.textContent = `نمایش ${new Intl.NumberFormat("fa-IR").format(first)} تا ${new Intl.NumberFormat("fa-IR").format(last)} از ${new Intl.NumberFormat("fa-IR").format(result.total)} کتاب`;
    empty.hidden = result.items.length !== 0;
    updatePagination(result);
  } catch (error) {
    grid.replaceChildren();
    count.textContent = "";
    pagination.hidden = true;
    errorMessage.textContent = error.message;
    errorPanel.hidden = false;
  } finally {
    grid.setAttribute("aria-busy", "false");
  }
}

async function loadAuthors() {
  const authors = await apiRequest("/api/books/authors");
  authorFilter.replaceChildren(new Option("همهٔ نویسندگان", "all"));
  authors.forEach((author) => {
    authorFilter.add(new Option(author.display_name || "نام ثبت نشده", String(author.id)));
  });
}

search.addEventListener("input", () => {
  window.clearTimeout(searchTimer);
  searchTimer = window.setTimeout(() => { page = 1; loadBooks(); }, 250);
});
availability.addEventListener("change", () => { page = 1; loadBooks(); });
authorFilter.addEventListener("change", () => { page = 1; loadBooks(); });
previousPage.addEventListener("click", () => { if (page > 1) { page -= 1; loadBooks(); } });
nextPage.addEventListener("click", () => { page += 1; loadBooks(); });
document.querySelector("[data-clear-filters]").addEventListener("click", () => {
  search.value = "";
  availability.value = "all";
  authorFilter.value = "all";
  page = 1;
  loadBooks();
});
document.querySelector("[data-retry]").addEventListener("click", (event) => {
  event.currentTarget.disabled = true;
  Promise.all([loadAuthors(), loadBooks()]).finally(() => { event.currentTarget.disabled = false; });
});

mountShell().then(async () => {
  try {
    await loadAuthors();
    await loadBooks();
  } catch (error) {
    errorMessage.textContent = error.message;
    errorPanel.hidden = false;
  }
});
