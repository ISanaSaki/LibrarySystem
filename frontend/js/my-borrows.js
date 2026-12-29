import { apiRequest } from "./api.js";
import { mountShell } from "./shell.js";
import { formatDate, makeNode, setToast } from "./ui.js";

const list = document.querySelector("[data-borrows]");
const empty = document.querySelector("[data-empty]");
const errorPanel = document.querySelector("[data-error]");
const errorMessage = document.querySelector("[data-error-message]");

function renderLoans(loans) {
  list.replaceChildren();
  loans.forEach((loan) => {
    const item = makeNode("article", "loan-item");
    const mark = makeNode("span", "loan-mark", "❧");
    mark.setAttribute("aria-hidden", "true");
    const copy = makeNode("div", "loan-copy");
    const title = makeNode("h2", "", loan.title || "بی‌عنوان");
    const date = makeNode("p", "", `امانت از ${formatDate(loan.borrowed_at)}`);
    copy.append(title, date);
    const button = makeNode("button", "button button-secondary", "بازگرداندن کتاب");
    button.type = "button";
    button.addEventListener("click", async () => {
      button.disabled = true;
      button.textContent = "در حال ثبت بازگشت…";
      try {
        await apiRequest(`/api/borrow/return/${encodeURIComponent(loan.book_id)}`, { method: "POST" });
        setToast("کتاب به قفسه بازگشت.");
        await loadLoans();
      } catch (requestError) {
        button.disabled = false;
        button.textContent = "بازگرداندن کتاب";
        setToast(requestError.message, "error");
      }
    });
    item.append(mark, copy, button);
    list.append(item);
  });
  empty.hidden = loans.length > 0;
}

async function loadLoans() {
  list.setAttribute("aria-busy", "true");
  errorPanel.hidden = true;
  empty.hidden = true;
  list.replaceChildren(makeNode("div", "loading-panel", "در حال دریافت فهرست امانت‌ها…"));
  try {
    const loans = await apiRequest("/api/reports/my-borrows");
    renderLoans(loans);
  } catch (error) {
    list.replaceChildren();
    errorMessage.textContent = error.message;
    errorPanel.hidden = false;
  } finally {
    list.setAttribute("aria-busy", "false");
  }
}

document.querySelector("[data-retry]").addEventListener("click", (event) => {
  event.currentTarget.disabled = true;
  loadLoans().finally(() => { event.currentTarget.disabled = false; });
});

async function init() {
  const user = await mountShell();
  if (!user) {
    window.location.replace("/login.html");
    return;
  }
  await loadLoans();
}

init();
