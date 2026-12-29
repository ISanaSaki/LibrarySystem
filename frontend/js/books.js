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
let books = [];

function renderBooks() {
  const query = search.value.trim().normalize("NFKC").toLocaleLowerCase("fa");
  const selectedAvailability = availability.value;
  const selectedAuthor = authorFilter.value;
  const filtered = books.filter((book) => {
    const matchesTitle = (book.title || "").normalize("NFKC").toLocaleLowerCase("fa").includes(query);
    const matchesAvailability = selectedAvailability === "all"
      || (selectedAvailability === "available" && book.is_available)
      || (selectedAvailability === "borrowed" && !book.is_available);
    const matchesAuthor = selectedAuthor === "all" || String(book.author_id) === selectedAuthor;
    return matchesTitle && matchesAvailability && matchesAuthor;
  });
  grid.replaceChildren(...filtered.map(createBookCard));
  count.textContent = `نمایش ${new Intl.NumberFormat("fa-IR").format(filtered.length)} کتاب از ${new Intl.NumberFormat("fa-IR").format(books.length)}`;
  empty.hidden = filtered.length !== 0;
}

async function loadBooks() {
  errorPanel.hidden = true;
  empty.hidden = true;
  grid.setAttribute("aria-busy", "true");
  grid.replaceChildren(...Array.from({ length: 8 }, createSkeletonCard));
  count.textContent = "در حال دریافت فهرست کتاب‌ها…";
  try {
    books = await apiRequest("/api/books/");
    const authors = new Map();
    books.forEach((book) => authors.set(String(book.author_id), book.author?.display_name || "نام ثبت نشده"));
    authorFilter.replaceChildren(new Option("همهٔ نویسندگان", "all"));
    [...authors.entries()].sort((a, b) => a[1].localeCompare(b[1], "fa")).forEach(([id, name]) => {
      authorFilter.add(new Option(name, id));
    });
    renderBooks();
  } catch (error) {
    grid.replaceChildren();
    count.textContent = "";
    errorMessage.textContent = error.message;
    errorPanel.hidden = false;
  } finally {
    grid.setAttribute("aria-busy", "false");
  }
}

search.addEventListener("input", renderBooks);
availability.addEventListener("change", renderBooks);
authorFilter.addEventListener("change", renderBooks);
document.querySelector("[data-clear-filters]").addEventListener("click", () => {
  search.value = "";
  availability.value = "all";
  authorFilter.value = "all";
  renderBooks();
});
document.querySelector("[data-retry]").addEventListener("click", (event) => {
  event.currentTarget.disabled = true;
  loadBooks().finally(() => { event.currentTarget.disabled = false; });
});

mountShell().then(loadBooks);
