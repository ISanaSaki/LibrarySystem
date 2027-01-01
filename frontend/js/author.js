import { apiRequest } from "./api.js";
import { mountShell } from "./shell.js";
import { makeNode, setToast } from "./ui.js";

const pageError = document.querySelector("[data-page-error]");
const authorContent = document.querySelector("[data-author-content]");
const createProfileCard = document.querySelector("[data-profile-create]");
const editProfileCard = document.querySelector("[data-profile-edit]");
const booksList = document.querySelector("[data-author-books]");
const booksEmpty = document.querySelector("[data-books-empty]");
const booksError = document.querySelector("[data-books-error]");
const booksErrorMessage = document.querySelector("[data-books-error-message]");
const editDialog = document.querySelector("[data-edit-dialog]");
const deleteDialog = document.querySelector("[data-delete-dialog]");
let currentAuthorId = null;
let selectedBook = null;

function showPageError(message) {
  pageError.replaceChildren(document.createTextNode(message));
  pageError.hidden = !message;
}

function makeAuthorBook(book) {
  const item = makeNode("article", "author-book-row");
  const copy = makeNode("div", "author-book-copy");
  copy.append(makeNode("h3", "", book.title || "بی‌عنوان"));
  copy.append(makeNode("p", "", book.description || "معرفی‌ای ثبت نشده است."));
  const actions = makeNode("div", "author-book-actions");
  const edit = makeNode("button", "button button-secondary", "ویرایش");
  edit.type = "button";
  edit.addEventListener("click", () => {
    selectedBook = book;
    document.querySelector("#edit-book-title").value = book.title || "";
    document.querySelector("#edit-book-description").value = book.description || "";
    editDialog.showModal();
  });
  const remove = makeNode("button", "button button-quiet", "حذف");
  remove.type = "button";
  remove.addEventListener("click", () => {
    selectedBook = book;
    document.querySelector("[data-delete-copy]").textContent = `کتاب «${book.title}» حذف شود؟ اگر سابقهٔ امانت داشته باشد، سامانه اجازهٔ حذف نمی‌دهد.`;
    deleteDialog.showModal();
  });
  actions.append(edit, remove);
  item.append(copy, actions);
  return item;
}

async function loadBooks() {
  booksList.setAttribute("aria-busy", "true");
  booksError.hidden = true;
  booksEmpty.hidden = true;
  booksList.replaceChildren(makeNode("div", "loading-panel", "در حال دریافت کتاب‌های شما…"));
  try {
    const books = await apiRequest("/api/reports/my-books");
    booksList.replaceChildren(...books.map(makeAuthorBook));
    booksEmpty.hidden = books.length > 0;
  } catch (error) {
    booksList.replaceChildren();
    booksErrorMessage.textContent = error.message;
    booksError.hidden = false;
  } finally {
    booksList.setAttribute("aria-busy", "false");
  }
}

async function submitForm(form, path, method, successText) {
  const button = form.querySelector("[data-submit]");
  const oldText = button.textContent;
  button.disabled = true;
  button.textContent = "در حال ذخیره…";
  try {
    const fields = new FormData(form);
    const body = Object.fromEntries([...fields.entries()].map(([key, value]) => [key, String(value).trim()]));
    if (path === "/api/authors/me") {
      Object.keys(body).forEach((key) => { if (!body[key]) delete body[key]; });
      if (!Object.keys(body).length) throw new Error("برای ذخیره، دست‌کم یک مقدار تازه وارد کنید.");
    }
    const saved = await apiRequest(path, { method, body: JSON.stringify(body) });
    if (saved.id && !currentAuthorId && path === "/api/authors/") {
      currentAuthorId = saved.id;
      createProfileCard.hidden = true;
      editProfileCard.hidden = false;
      document.querySelector("[data-create-book]").scrollIntoView({ block: "center", behavior: "smooth" });
    }
    form.reset();
    setToast(successText);
    if (path.includes("/books")) await loadBooks();
    return true;
  } catch (error) {
    setToast(error.message, "error");
    return false;
  } finally {
    button.disabled = false;
    button.textContent = oldText;
  }
}

document.querySelector("[data-create-profile]").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (event.currentTarget.reportValidity()) await submitForm(event.currentTarget, "/api/authors/", "POST", "نمایهٔ نویسنده ساخته شد.");
});

document.querySelector("[data-update-profile]").addEventListener("submit", async (event) => {
  event.preventDefault();
  await submitForm(event.currentTarget, "/api/authors/me", "PUT", "تغییرهای نمایه ذخیره شد.");
});

document.querySelector("[data-create-book]").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!currentAuthorId) {
    setToast("ابتدا نمایهٔ نویسنده‌تان را بسازید.", "error");
    return;
  }
  if (event.currentTarget.reportValidity()) await submitForm(event.currentTarget, "/api/books/", "POST", "کتاب به قفسه افزوده شد.");
});

document.querySelector("[data-edit-book]").addEventListener("submit", async (event) => {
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
    await loadBooks();
  } catch (error) {
    setToast(error.message, "error");
  } finally {
    button.disabled = false;
  }
});

document.querySelector("[data-close-edit]").addEventListener("click", () => editDialog.close());
document.querySelector("[data-cancel-delete]").addEventListener("click", () => deleteDialog.close());
document.querySelector("[data-confirm-delete]").addEventListener("click", async (event) => {
  if (!selectedBook) return;
  const button = event.currentTarget;
  button.disabled = true;
  try {
    await apiRequest(`/api/books/${selectedBook.id}`, { method: "DELETE" });
    deleteDialog.close();
    setToast("کتاب حذف شد.");
    await loadBooks();
  } catch (error) {
    deleteDialog.close();
    setToast(error.message, "error");
  } finally {
    button.disabled = false;
  }
});

document.querySelector("[data-books-retry]").addEventListener("click", (event) => {
  event.currentTarget.disabled = true;
  loadBooks().finally(() => { event.currentTarget.disabled = false; });
});

async function init() {
  try {
    const user = await mountShell();
    if (!user || user.role !== "author") {
      showPageError("این پنل برای حساب نویسنده است. با حساب نویسنده وارد شوید.");
      const signIn = makeNode("a", "form-link", "ورود با حساب نویسنده");
      signIn.href = "/login.html";
      pageError.append(signIn);
      return;
    }
    authorContent.hidden = false;
    currentAuthorId = user.author_id;
    createProfileCard.hidden = Boolean(currentAuthorId);
    editProfileCard.hidden = !currentAuthorId;
    if (currentAuthorId) {
      const author = await apiRequest("/api/authors/me");
      document.querySelector("#update-display-name").value = author.display_name || "";
      document.querySelector("#update-bio").value = author.bio || "";
      await loadBooks();
    }
    else {
      booksList.replaceChildren();
      booksEmpty.hidden = false;
    }
  } catch (error) {
    showPageError(error.message);
  }
}

init();
