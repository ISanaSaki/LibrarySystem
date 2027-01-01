import { apiRequest } from "./api.js";
import { mountShell } from "./shell.js";
import { formatDate, makeNode, setToast } from "./ui.js";

const content = document.querySelector("[data-profile-content]");
const errorPanel = document.querySelector("[data-profile-error]");
const errorMessage = document.querySelector("[data-profile-error-message]");
const profileForm = document.querySelector("[data-profile-form]");
const passwordForm = document.querySelector("[data-password-form]");
const activeList = document.querySelector("[data-active-loans]");
const activeEmpty = document.querySelector("[data-active-empty]");
const historyList = document.querySelector("[data-loan-history]");
const historyEmpty = document.querySelector("[data-history-empty]");

function renderLoanList(target, loans, empty, history = false) {
  target.replaceChildren();
  loans.forEach((loan) => {
    const item = makeNode("article", "profile-loan-item");
    const copy = makeNode("div", "profile-loan-copy");
    copy.append(makeNode("h3", "", loan.title || "بی‌عنوان"));
    copy.append(makeNode("p", "", `امانت از ${formatDate(loan.borrowed_at)}`));
    copy.append(makeNode("p", loan.is_overdue ? "loan-overdue" : "", `سررسید ${formatDate(loan.due_date)}${loan.is_overdue ? " · دارای دیرکرد" : ""}`));
    if (!history && loan.renewal_count < 1) {
      const renew = makeNode("button", "button button-secondary", "تمدید مهلت");
      renew.type = "button";
      renew.addEventListener("click", async () => {
        renew.disabled = true;
        try {
          await apiRequest(`/api/borrow/renew/${loan.book_id}`, { method: "POST" });
          setToast("مهلت امانت تمدید شد.");
          await loadProfile();
        } catch (error) {
          setToast(error.message, "error");
          renew.disabled = false;
        }
      });
      item.append(renew);
    } else if (!history) {
      item.append(makeNode("p", "field-hint", "این امانت یک‌بار تمدید شده است."));
    }
    if (history) {
      copy.append(makeNode("p", "", loan.returned_at
        ? `بازگشت در ${formatDate(loan.returned_at)}`
        : "هنوز در امانت شماست"));
    }
    item.append(copy);
    target.append(item);
  });
  empty.hidden = loans.length > 0;
}

async function loadProfile() {
  const [profile, activeLoans, loanHistory] = await Promise.all([
    apiRequest("/api/users/me"),
    apiRequest("/api/reports/my-borrows"),
    apiRequest("/api/borrow/history"),
  ]);

  profileForm.elements.email.value = profile.email;
  profileForm.elements.full_name.value = profile.full_name || "";
  profileForm.elements.phone.value = profile.phone || "";
  renderLoanList(activeList, activeLoans, activeEmpty);
  renderLoanList(historyList, loanHistory, historyEmpty, true);
  content.hidden = false;
}

profileForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!profileForm.reportValidity()) return;
  const button = profileForm.querySelector("[data-profile-submit]");
  button.disabled = true;
  try {
    const values = new FormData(profileForm);
    const profile = await apiRequest("/api/users/me", {
      method: "PUT",
      body: JSON.stringify({
        full_name: String(values.get("full_name")),
        phone: String(values.get("phone")),
      }),
    });
    profileForm.elements.full_name.value = profile.full_name || "";
    profileForm.elements.phone.value = profile.phone || "";
    setToast("اطلاعات نمایه ذخیره شد.");
  } catch (error) {
    setToast(error.message, "error");
  } finally {
    button.disabled = false;
  }
});

passwordForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!passwordForm.reportValidity()) return;
  const values = new FormData(passwordForm);
  const currentPassword = String(values.get("current_password"));
  const newPassword = String(values.get("new_password"));
  if (newPassword !== String(values.get("confirm_password"))) {
    setToast("گذرواژهٔ تازه و تکرار آن یکسان نیستند.", "error");
    return;
  }

  const button = passwordForm.querySelector("[data-password-submit]");
  button.disabled = true;
  try {
    await apiRequest("/api/users/me/password", {
      method: "PUT",
      body: JSON.stringify({ current_password: currentPassword, new_password: newPassword }),
    });
    passwordForm.reset();
    setToast("گذرواژه تغییر کرد.");
  } catch (error) {
    setToast(error.message, "error");
  } finally {
    button.disabled = false;
  }
});

async function init() {
  const user = await mountShell();
  if (!user) {
    window.location.replace("/login.html");
    return;
  }
  try {
    await loadProfile();
  } catch (error) {
    errorMessage.textContent = error.message;
    errorPanel.hidden = false;
  }
}

init();
