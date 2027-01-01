import { initMotion } from "./motion.js";

const savedTheme = localStorage.getItem("library_theme");
if (savedTheme === "dark") document.documentElement.dataset.theme = "dark";
initMotion();

window.addEventListener("scroll", () => {
  document.querySelector(".site-header")?.classList.toggle("is-scrolled", window.scrollY > 8);
}, { passive: true });

document.addEventListener("click", (event) => {
  const themeButton = event.target.closest("[data-theme-toggle]");
  if (themeButton) {
    const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    localStorage.setItem("library_theme", next);
    themeButton.setAttribute("aria-pressed", String(next === "dark"));
    return;
  }

  const control = event.target.closest(".button, .nav-link, .theme-toggle");
  if (!control) return;
  if (control.matches("[data-logout]")) {
    sessionStorage.removeItem("library_token");
    window.location.assign("/");
    return;
  }
  control.classList.remove("is-activated");
  requestAnimationFrame(() => control.classList.add("is-activated"));
  window.setTimeout(() => control.classList.remove("is-activated"), 650);
});

if (window.matchMedia("(hover: hover) and (pointer: fine)").matches
  && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
  document.addEventListener("pointermove", (event) => {
    const card = event.target.closest?.(".book-card");
    if (!card || event.pointerType !== "mouse") return;
    const bounds = card.getBoundingClientRect();
    const horizontal = (event.clientX - bounds.left) / bounds.width - 0.5;
    const vertical = (event.clientY - bounds.top) / bounds.height - 0.5;
    card.style.setProperty("--tilt-x", `${(-vertical * 4).toFixed(2)}deg`);
    card.style.setProperty("--tilt-y", `${(horizontal * 5).toFixed(2)}deg`);
  }, { passive: true });

  document.addEventListener("pointerout", (event) => {
    const card = event.target.closest?.(".book-card");
    if (!card || (event.relatedTarget instanceof Node && card.contains(event.relatedTarget))) return;
    card.style.removeProperty("--tilt-x");
    card.style.removeProperty("--tilt-y");
  }, { passive: true });
}
