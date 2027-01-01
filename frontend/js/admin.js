import { apiRequest } from "./api.js";
import { animateCounter } from "./motion.js";
import { mountShell } from "./shell.js";
import { makeNode, setToast } from "./ui.js";

const dashboard = document.querySelector("[data-dashboard]");
const dashboardError = document.querySelector("[data-dashboard-error]");
const dashboardErrorMessage = document.querySelector("[data-dashboard-error-message]");
const dashboardLogin = document.querySelector("[data-dashboard-login]");
const authorSelect = document.querySelector("#admin-author-id");
const authorsList = document.querySelector("[data-authors]");
const authorsEmpty = document.querySelector("[data-authors-empty]");
const borrowedList = document.querySelector("[data-borrowed-books]");
const borrowedEmpty = document.querySelector("[data-borrowed-empty]");
const allBooksList = document.querySelector("[data-all-books]");
const allBooksEmpty = document.querySelector("[data-all-books-empty]");
const allBooksError = document.querySelector("[data-all-books-error]");
const allBooksErrorMessage = document.querySelector("[data-all-books-error-message]");
const adminBookPages = document.querySelector("[data-admin-book-pages]");
const adminBookPrevious = document.querySelector("[data-admin-book-previous]");
const adminBookNext = document.querySelector("[data-admin-book-next]");
const adminBookPageLabel = document.querySelector("[data-admin-book-page-label]");
const usersList = document.querySelector("[data-users]");
const usersEmpty = document.querySelector("[data-users-empty]");
const editDialog = document.querySelector("[data-admin-edit-dialog]");
const deleteDialog = document.querySelector("[data-admin-delete-dialog]");
let selectedBook = null;
let adminBookPage = 1;
let currentAdminId = null;

function renderAuthors(authors) {
  authorsList.replaceChildren();
  authorSelect.replaceChildren(new Option(authors.length ? "یک نویسنده انتخاب کنید" : "نویسنده‌ای موجود نیست", ""));
  authorSelect.disabled = authors.length === 0;
  authors.forEach((author) => {
    const name = author.display_name || "نام ثبت نشده";
    const item = makeNode("li");
    item.append(makeNode("strong", "", name));
    if (author.bio) item.append(makeNode("small", "", author.bio));
    authorsList.append(item);
    authorSelect.add(new Option(name, String(author.id)));
  });
  authorsEmpty.hidden = authors.length > 0;
}

function renderBorrowed(books) {
  borrowedList.replaceChildren();
  books.forEach((book) => {
    const item = makeNode("article", "admin-borrow-item");
    const copy = makeNode("div");
    copy.append(makeNode("strong", "", book.title || "بی‌عنوان"));
    copy.append(makeNode("small", "", `امانت‌دار: ${book.borrower_name} (${book.borrower_email})`));
    copy.append(makeNode("small", "", `امانت از ${formatAdminDate(book.borrowed_at)} · سررسید ${formatAdminDate(book.due_date)}`));
    const badge = makeNode("span", `badge ${book.is_overdue ? "badge-overdue" : "badge-borrowed"}`, book.is_overdue ? "دیرکرد" : "در امانت");
    item.append(copy, badge);
    borrowedList.append(item);
  });
  borrowedEmpty.hidden = books.length > 0;
}

function formatAdminDate(value) {
  return value ? new Intl.DateTimeFormat("fa-IR", { dateStyle: "medium" }).format(new Date(value)) : "ثبت نشده";
}

function renderUsers(users) {
  usersList.replaceChildren();
  users.forEach((user) => {
    const item = makeNode("li", "admin-user-row");
    const copy = makeNode("div");
    copy.append(makeNode("strong", "", user.full_name || user.email));
    copy.append(makeNode("small", "", `${user.email} · ${user.role === "author" ? "نویسنده" : user.role === "admin" ? "مدیر" : "خواننده"}`));
    const button = makeNode("button", `button ${user.is_active ? "button-quiet" : "button-secondary"}`, user.is_active ? "غیرفعال‌کردن" : "فعال‌کردن");
    button.type = "button";
    if (user.id === currentAdminId) {
      button.disabled = true;
      button.textContent = "حساب شما";
    }
    button.addEventListener("click", async () => {
      button.disabled = true;
      try {
        await apiRequest(`/api/users/${user.id}/status`, {
          method: "PATCH",
          body: JSON.stringify({ is_active: !user.is_active }),
        });
        setToast(user.is_active ? "حساب کاربر غیرفعال شد." : "حساب کاربر دوباره فعال شد.");
        await loadDashboard();
      } catch (error) {
        setToast(error.message, "error");
      } finally {
        button.disabled = false;
      }
    });
    item.append(copy, button);
    usersList.append(item);
  });
  usersEmpty.hidden = users.length > 0;
}

function makeAdminBook(book) {
  const item = makeNode("article", "admin-book-row");
  const copy = makeNode("div", "author-book-copy");
  copy.append(makeNode("h3", "", book.title || "بی‌عنوان"));
  copy.append(makeNode("p", "", `نویسنده: ${book.author?.display_name || "نام ثبت نشده"}`));
  const actions = makeNode("div", "author-book-actions");
  const edit = makeNode("button", "button button-secondary", "ویرایش");
  edit.type = "button";
  edit.addEventListener("click", () => {
    selectedBook = book;
    document.querySelector("#admin-edit-title-field").value = book.title || "";
    document.querySelector("#admin-edit-description").value = book.description || "";
    editDialog.showModal();
  });
  const remove = makeNode("button", "button button-quiet", "حذف");
  remove.type = "button";
  remove.addEventListener("click", () => {
    selectedBook = book;
    document.querySelector("[data-admin-delete-copy]").textContent = `کتاب «${book.title}» حذف شود؟ حذف کتاب دارای سابقهٔ امانت با پیام خطا متوقف می‌شود.`;
    deleteDialog.showModal();
  });
  actions.append(edit, remove);
  item.append(copy, actions);
  return item;
}

async function loadBooks() {
  allBooksList.setAttribute("aria-busy", "true");
  allBooksError.hidden = true;
  try {
    const result = await apiRequest(`/api/books/?page=${adminBookPage}&page_size=8`);
    allBooksList.replaceChildren(...result.items.map(makeAdminBook));
    allBooksEmpty.hidden = result.items.length > 0;
    adminBookPages.hidden = result.pages <= 1;
    adminBookPrevious.disabled = result.page <= 1;
    adminBookNext.disabled = result.page >= result.pages;
    adminBookPageLabel.textContent = `صفحهٔ ${new Intl.NumberFormat("fa-IR").format(result.page)} از ${new Intl.NumberFormat("fa-IR").format(result.pages)}`;
  } catch (error) {
    allBooksList.replaceChildren();
    allBooksErrorMessage.textContent = error.message;
    allBooksError.hidden = false;
  } finally {
    allBooksList.setAttribute("aria-busy", "false");
  }
}

async function loadDashboard() {
  dashboard.setAttribute("aria-busy", "true");
  dashboardError.hidden = true;
  try {
    const [stats, authors, borrowedBooks, users] = await Promise.all([
      apiRequest("/api/reports/stats"),
      apiRequest("/api/authors/"),
      apiRequest("/api/reports/borrowed-books"),
      apiRequest("/api/users/"),
    ]);
    animateCounter(document.querySelector("[data-total]"), stats.total);
    animateCounter(document.querySelector("[data-available]"), stats.available);
    animateCounter(document.querySelector("[data-borrowed]"), stats.borrowed);
    renderAuthors(authors);
    renderBorrowed(borrowedBooks);
    renderUsers(users);
    await loadBooks();
  } catch (error) {
    dashboardErrorMessage.textContent = error.message;
    dashboardError.hidden = false;
  } finally {
    dashboard.setAttribute("aria-busy", "false");
  }
}

document.querySelector("[data-admin-create-book]").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.currentTarget;
  if (!form.reportValidity()) return;
  const button = form.querySelector("[data-submit]");
  const oldText = button.textContent;
  button.disabled = true;
  button.textContent = "در حال ثبت…";
  try {
    const values = new FormData(form);
    await apiRequest("/api/books/", {
      method: "POST",
      body: JSON.stringify({
        title: String(values.get("title")).trim(),
        description: String(values.get("description")).trim() || null,
        author_id: Number(values.get("author_id")),
      }),
    });
    form.reset();
    setToast("کتاب به قفسه افزوده شد.");
    await loadDashboard();
  } catch (error) {
    setToast(error.message, "error");
  } finally {
    button.disabled = false;
    button.textContent = oldText;
  }
});

document.querySelector("[data-admin-edit]").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!selectedBook || !event.currentTarget.reportValidity()) return;
  const form = event.currentTarget;
  const button = form.querySelector("[data-submit]");
  button.disabled = true;
  try {
    const values = new FormData(form);
    await apiRequest(`/api/books/${selectedBook.id}`, {
      method: "PUT",
      body: JSON.stringify({ title: String(values.get("title")).trim(), description: String(values.get("description")).trim() }),
    });
    editDialog.close();
    setToast("تغییرهای کتاب ذخیره شد.");
    await loadDashboard();
  } catch (error) {
    setToast(error.message, "error");
  } finally {
    button.disabled = false;
  }
});

document.querySelector("[data-admin-cancel-edit]").addEventListener("click", () => editDialog.close());
document.querySelector("[data-admin-cancel-delete]").addEventListener("click", () => deleteDialog.close());
document.querySelector("[data-admin-confirm-delete]").addEventListener("click", async (event) => {
  if (!selectedBook) return;
  const button = event.currentTarget;
  button.disabled = true;
  try {
    await apiRequest(`/api/books/${selectedBook.id}`, { method: "DELETE" });
    deleteDialog.close();
    setToast("کتاب حذف شد.");
    await loadDashboard();
  } catch (error) {
    deleteDialog.close();
    setToast(error.message, "error");
  } finally {
    button.disabled = false;
  }
});

document.querySelector("[data-dashboard-retry]").addEventListener("click", (event) => {
  event.currentTarget.disabled = true;
  loadDashboard().finally(() => { event.currentTarget.disabled = false; });
});
document.querySelector("[data-all-books-retry]").addEventListener("click", (event) => {
  event.currentTarget.disabled = true;
  loadBooks().finally(() => { event.currentTarget.disabled = false; });
});
adminBookPrevious.addEventListener("click", () => {
  if (adminBookPage > 1) {
    adminBookPage -= 1;
    loadBooks();
  }
});
adminBookNext.addEventListener("click", () => {
  adminBookPage += 1;
  loadBooks();
});

async function init() {
  const user = await mountShell();
  if (!user || user.role !== "admin") {
    dashboardErrorMessage.textContent = "این پنل فقط برای مدیر کتابخانه است.";
    dashboardError.hidden = false;
    dashboardError.querySelector("[data-dashboard-retry]").hidden = true;
    dashboardLogin.hidden = false;
    return;
  }
  currentAdminId = user.id;
  dashboard.hidden = false;
  await loadDashboard();
}

init();
