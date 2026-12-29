import { apiRequest } from "./api.js";
import { mountShell } from "./shell.js";
import { setMessage } from "./ui.js";

const form = document.querySelector("[data-register-form]");
const error = document.querySelector("[data-form-error]");
const submit = form.querySelector("[data-submit]");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!form.reportValidity()) return;
  const originalLabel = submit.textContent;
  submit.disabled = true;
  submit.textContent = "در حال ساخت حساب…";
  setMessage(error, "");
  const fields = new FormData(form);
  const account = {
    email: String(fields.get("email")).trim(),
    password: String(fields.get("password")),
    role: String(fields.get("role")),
  };
  try {
    await apiRequest("/api/auth/register", { method: "POST", body: JSON.stringify(account) });
    setMessage(error, "حساب ساخته شد. اکنون وارد شوید.", "success");
    const link = document.createElement("a");
    link.className = "form-link";
    link.href = "/login.html";
    link.textContent = "رفتن به ورود";
    form.append(link);
    submit.textContent = "حساب ساخته شد";
  } catch (requestError) {
    setMessage(error, requestError.message, "error");
    submit.disabled = false;
    submit.textContent = originalLabel;
  }
});

mountShell();
