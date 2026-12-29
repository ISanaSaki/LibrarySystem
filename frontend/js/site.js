const savedTheme = localStorage.getItem("library_theme");
if (savedTheme === "dark") document.documentElement.dataset.theme = "dark";

document.addEventListener("click", (event) => {
  const themeButton = event.target.closest("[data-theme-toggle]");
  if (themeButton) {
    const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    localStorage.setItem("library_theme", next);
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
