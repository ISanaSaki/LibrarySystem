import { apiRequest } from "./api.js";
import { mountShell } from "./shell.js";

const statsPanel = document.querySelector("[data-stats]");
const errorPanel = document.querySelector("[data-stats-error]");
const fields = {
  total: document.querySelector("[data-total]"),
  available: document.querySelector("[data-available]"),
  borrowed: document.querySelector("[data-borrowed]"),
};

async function loadStats() {
  statsPanel.setAttribute("aria-busy", "true");
  errorPanel.hidden = true;
  errorPanel.replaceChildren();
  Object.values(fields).forEach((field) => {
    field.classList.add("skeleton");
    field.textContent = "";
  });
  try {
    const stats = await apiRequest("/api/reports/stats");
    Object.entries(fields).forEach(([key, field]) => {
      field.classList.remove("skeleton");
      field.textContent = new Intl.NumberFormat("fa-IR").format(stats[key]);
      field.removeAttribute("aria-label");
    });
  } catch (error) {
    errorPanel.textContent = `${error.message} `;
    const retry = document.createElement("button");
    retry.className = "text-button";
    retry.type = "button";
    retry.textContent = "تلاش دوباره";
    retry.addEventListener("click", async () => {
      retry.disabled = true;
      retry.textContent = "در حال تلاش…";
      await loadStats();
    }, { once: true });
    errorPanel.append(retry);
    Object.values(fields).forEach((field) => field.classList.remove("skeleton"));
  } finally {
    statsPanel.setAttribute("aria-busy", "false");
  }
}

mountShell().then(loadStats);
