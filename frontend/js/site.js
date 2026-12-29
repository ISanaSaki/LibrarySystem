const savedTheme = localStorage.getItem("library_theme");
if (savedTheme === "dark") document.documentElement.dataset.theme = "dark";

document.querySelectorAll("[data-theme-toggle]").forEach((button) => {
  button.addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    localStorage.setItem("library_theme", next);
  });
});

document.querySelectorAll(".button, .nav-link, .theme-toggle").forEach((control) => {
  control.addEventListener("click", () => {
    control.classList.remove("is-activated");
    requestAnimationFrame(() => control.classList.add("is-activated"));
    window.setTimeout(() => control.classList.remove("is-activated"), 650);
  });
});
