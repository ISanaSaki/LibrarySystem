import { mountShell } from "./shell.js";

mountShell();

const dialog = document.querySelector("[data-demo-dialog]");
document.querySelector("[data-open-dialog]").addEventListener("click", () => dialog.showModal());
document.querySelectorAll("[data-close-dialog]").forEach((button) => {
  button.addEventListener("click", () => dialog.close());
});

const toast = document.querySelector("[data-toast]");
document.querySelector("[data-toast-trigger]").addEventListener("click", (event) => {
  toast.hidden = false;
  event.currentTarget.classList.add("is-activated");
  window.setTimeout(() => {
    toast.hidden = true;
    event.currentTarget.classList.remove("is-activated");
  }, 2400);
});

document.querySelector("[data-check-demo]").addEventListener("click", (event) => {
  event.currentTarget.classList.remove("is-activated");
  requestAnimationFrame(() => event.currentTarget.classList.add("is-activated"));
});
