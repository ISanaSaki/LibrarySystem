import { apiRequest } from "./api.js";
import "./site.js";

const ns = "http://www.w3.org/2000/svg";

function node(tag, className = "", text = "") {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text) element.textContent = text;
  return element;
}

function bookIcon() {
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", "0 0 32 32");
  svg.setAttribute("class", "icon icon-book");
  svg.setAttribute("aria-hidden", "true");
  const fill = document.createElementNS(ns, "path");
  fill.setAttribute("class", "icon-fill");
  fill.setAttribute("d", "M4 8.5c4.8-2 8.8-1.6 12 1.2v17c-3.2-2.8-7.2-3.2-12-1.2zM28 8.5c-4.8-2-8.8-1.6-12 1.2v17c3.2-2.8 7.2-3.2 12-1.2z");
  const line = document.createElementNS(ns, "path");
  line.setAttribute("class", "icon-line");
  line.setAttribute("d", "M16 9.7c-3.2-2.8-7.2-3.2-12-1.2v17c4.8-2 8.8-1.6 12 1.2m0-17c3.2-2.8 7.2-3.2 12-1.2v17c-4.8-2-8.8-1.6-12 1.2m0-17v17");
  svg.append(fill, line);
  return svg;
}

function addLink(nav, href, label, activePath) {
  const link = node("a", "nav-link", label);
  link.href = href;
  if (activePath === href || (href === "/" && activePath === "/index.html")) {
    link.classList.add("is-current");
    link.setAttribute("aria-current", "page");
  }
  nav.append(link);
}

export async function mountShell() {
  const host = document.querySelector("[data-site-header]");
  if (!host) return null;

  let user = null;
  if (sessionStorage.getItem("library_token")) {
    try { user = await apiRequest("/api/users/me"); } catch { user = null; }
  }

  const header = node("div", "site-header");
  const brand = node("a", "brand");
  brand.href = "/";
  brand.setAttribute("aria-label", "کنج دنج (KonjDenj), صفحهٔ خانه");
  const mark = node("span", "brand-mark");
  mark.append(bookIcon());
  const copy = node("span", "brand-copy");
  copy.append(node("strong", "", "کنج دنج"), node("small", "", "KonjDenj"));
  brand.append(mark, copy);

  const nav = node("nav", "main-nav");
  nav.setAttribute("aria-label", "پیمایش اصلی");
  const path = window.location.pathname;
  addLink(nav, "/", "خانه", path);
  addLink(nav, "/books.html", "قفسه", path);
  if (user) {
    addLink(nav, "/profile.html", "نمایهٔ من", path);
    addLink(nav, "/my-borrows.html", "امانت‌های من", path);
    if (user.role === "author") addLink(nav, "/author.html", "پنل نویسنده", path);
    if (user.role === "admin") addLink(nav, "/admin.html", "پنل مدیر", path);
  } else {
    addLink(nav, "/login.html", "ورود", path);
    addLink(nav, "/register.html", "ثبت‌نام", path);
  }

  const actions = node("div", "header-actions");
  const theme = node("button", "theme-toggle");
  theme.type = "button";
  theme.dataset.themeToggle = "";
  theme.setAttribute("aria-label", "تغییر پوستهٔ رنگی");
  theme.setAttribute("aria-pressed", String(document.documentElement.dataset.theme === "dark"));
  const moon = document.createElementNS(ns, "svg");
  moon.setAttribute("viewBox", "0 0 24 24");
  moon.setAttribute("class", "icon icon-moon");
  moon.setAttribute("aria-hidden", "true");
  const moonFill = document.createElementNS(ns, "path");
  moonFill.setAttribute("class", "icon-fill");
  moonFill.setAttribute("d", "M19.2 15.8A8 8 0 0 1 8.2 4.8a8.6 8.6 0 1 0 11 11z");
  const moonLine = document.createElementNS(ns, "path");
  moonLine.setAttribute("class", "icon-line");
  moonLine.setAttribute("d", "M19.2 15.8A8 8 0 0 1 8.2 4.8a8.6 8.6 0 1 0 11 11z");
  moon.append(moonFill, moonLine);
  theme.append(moon, node("span", "theme-toggle-label", "پوسته"));
  actions.append(theme);
  if (user) {
    const logout = node("button", "logout-button", "خروج");
    logout.type = "button";
    logout.dataset.logout = "";
    actions.append(logout);
  }

  header.append(brand, nav, actions);
  host.replaceChildren(header);
  return user;
}
