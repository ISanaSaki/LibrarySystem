import { apiRequest } from "./api.js";
import { mountShell } from "./shell.js";
import { setMessage } from "./ui.js";

const form = document.querySelector("[data-login-form]");
const error = document.querySelector("[data-form-error]");
const submit = form.querySelector("[data-submit]");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!form.reportValidity()) return;
  const originalLabel = submit.textContent;
  submit.disabled = true;
  submit.textContent = "در حال ورود…";
  setMessage(error, "");
  const fields = new FormData(form);
  const body = new URLSearchParams({ username: String(fields.get("email")).trim(), password: String(fields.get("password")) });
  try {
    const token = await apiRequest("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body,
    });
    sessionStorage.setItem("library_token", token.access_token);
    const user = await apiRequest("/api/users/me");
    const destination = user.role === "author" ? "/author.html" : user.role === "admin" ? "/admin.html" : "/my-borrows.html";
    window.location.assign(destination);
  } catch (requestError) {
    setMessage(error, requestError.message, "error");
    submit.disabled = false;
    submit.textContent = originalLabel;
  }
});

mountShell();
