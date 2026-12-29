import { apiRequest } from "./api.js";
import { mountShell } from "./shell.js";
import { createBookCover, formatDate, makeNode, setToast } from "./ui.js";

const detail = document.querySelector("[data-detail]");
const errorPanel = document.querySelector("[data-error]");
const errorMessage = document.querySelector("[data-error-message]");
const id = new URLSearchParams(window.location.search).get("id");

function renderBook(book, user, borrowedByMe) {
  detail.replaceChildren();
  const layout = makeNode("div", "detail-layout");
  const coverPanel = makeNode("div", "detail-cover-panel");
  coverPanel.append(createBookCover(book.title));
  const copy = makeNode("section", "detail-copy");
  const status = makeNode("span", `badge ${book.is_available ? "badge-available" : "badge-borrowed"}`, book.is_available ? "آمادهٔ امانت" : "در امانت");
  const title = makeNode("h1", "", book.title || "بی‌عنوان");
  const authorName = book.author?.display_name || "نام نویسنده ثبت نشده";
  const author = makeNode("p", "detail-author", `نویسنده: ${authorName}`);
  const description = makeNode("p", "detail-description", book.description || "برای این کتاب هنوز معرفی‌ای ثبت نشده است.");
  const created = makeNode("p", "field-hint", `افزوده‌شده در ${formatDate(book.created_at)}`);
  const actions = makeNode("div", "detail-actions");
  if (!user) {
    const signIn = makeNode("a", "button button-primary", "برای امانت وارد شوید");
    signIn.href = "/login.html";
    actions.append(signIn);
  } else if (borrowedByMe) {
    const returnButton = makeNode("button", "button button-primary", "بازگرداندن کتاب");
    returnButton.type = "button";
    returnButton.addEventListener("click", async () => {
      returnButton.disabled = true;
      returnButton.textContent = "در حال ثبت بازگشت…";
      try {
        await apiRequest(`/api/borrow/return/${book.id}`, { method: "POST" });
        setToast("کتاب به قفسه بازگشت.");
        await loadBook(user);
      } catch (error) {
        returnButton.disabled = false;
        returnButton.textContent = "بازگرداندن کتاب";
        setToast(error.message, "error");
      }
    });
    actions.append(returnButton);
  } else if (book.is_available) {
    const borrowButton = makeNode("button", "button button-primary", "امانت گرفتن کتاب");
    borrowButton.type = "button";
    borrowButton.addEventListener("click", async () => {
      borrowButton.disabled = true;
      borrowButton.textContent = "در حال ثبت امانت…";
      try {
        await apiRequest(`/api/borrow/borrow/${book.id}`, { method: "POST" });
        setToast("کتاب برای شما ثبت شد.");
        await loadBook(user);
      } catch (error) {
        borrowButton.disabled = false;
        borrowButton.textContent = "امانت گرفتن کتاب";
        setToast(error.message, "error");
      }
    });
    actions.append(borrowButton);
  } else {
    actions.append(makeNode("p", "status-line", "این کتاب اکنون در امانت خوانندهٔ دیگری است."));
  }
  copy.append(status, title, author, description, created, actions);
  layout.append(coverPanel, copy);
  detail.append(layout);
}

async function loadBook(user) {
  detail.setAttribute("aria-busy", "true");
  try {
    if (!id || !/^\d+$/.test(id)) throw new Error("شناسهٔ کتاب معتبر نیست. از قفسه دوباره انتخاب کنید.");
    const book = await apiRequest(`/api/books/${encodeURIComponent(id)}`);
    let borrowedByMe = false;
    if (user) {
      const loans = await apiRequest("/api/reports/my-borrows");
      borrowedByMe = loans.some((loan) => String(loan.book_id) === String(book.id));
    }
    renderBook(book, user, borrowedByMe);
    document.title = `${book.title} | کنج دنج`;
    errorPanel.hidden = true;
  } catch (error) {
    detail.replaceChildren();
    errorMessage.textContent = error.message;
    errorPanel.hidden = false;
  } finally {
    detail.setAttribute("aria-busy", "false");
  }
}

mountShell().then(loadBook);
