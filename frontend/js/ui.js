export function makeNode(tag, className = "", text = "") {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== "") element.textContent = String(text);
  return element;
}

export function setMessage(host, message, kind = "info") {
  host.replaceChildren();
  host.className = `feedback feedback-${kind}`;
  host.hidden = !message;
  if (message) host.textContent = message;
}

export function setToast(message, kind = "success") {
  let toast = document.querySelector("[data-live-toast]");
  if (!toast) {
    toast = makeNode("div", "toast");
    toast.dataset.liveToast = "";
    toast.setAttribute("role", "status");
    toast.setAttribute("aria-live", "polite");
    document.body.append(toast);
  }
  toast.className = `toast toast-${kind}`;
  toast.textContent = message;
  toast.hidden = false;
  window.clearTimeout(toast.hideTimer);
  toast.hideTimer = window.setTimeout(() => { toast.hidden = true; }, 2600);
}

export function formatDate(value) {
  if (!value) return "زمان ثبت نشده";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "زمان ثبت نشده";
  return new Intl.DateTimeFormat("fa-IR", { dateStyle: "medium" }).format(date);
}

export function createBookCover(title, compact = false) {
  const cover = makeNode("div", compact ? "book-cover-art book-cover-compact" : "book-cover-art");
  cover.setAttribute("aria-hidden", "true");
  cover.append(makeNode("span", "cover-ornament", "❧"));
  cover.append(makeNode("span", "cover-title", title || "بی‌عنوان"));
  cover.append(makeNode("span", "cover-subtitle", "دفتر کتابخانهٔ کنج دنج"));
  return cover;
}

export function createBookCard(book) {
  const card = makeNode("article", "book-card");
  const coverLink = makeNode("a", "book-card-cover-link");
  coverLink.href = `/book.html?id=${encodeURIComponent(book.id)}`;
  coverLink.setAttribute("aria-label", `جزئیات کتاب ${book.title}`);
  coverLink.append(createBookCover(book.title));
  const body = makeNode("div", "book-card-body");
  const title = makeNode("h2", "book-card-title");
  const titleLink = makeNode("a", "", book.title || "بی‌عنوان");
  titleLink.href = `/book.html?id=${encodeURIComponent(book.id)}`;
  title.append(titleLink);
  const authorName = book.author?.display_name || "نام نویسنده ثبت نشده";
  const author = makeNode("p", "book-card-author", `نویسنده: ${authorName}`);
  const available = Boolean(book.is_available);
  const badge = makeNode("span", `badge ${available ? "badge-available" : "badge-borrowed"}`, available ? "آمادهٔ امانت" : "در امانت");
  badge.setAttribute("aria-label", `وضعیت: ${available ? "آمادهٔ امانت" : "در امانت"}`);
  body.append(title, author, badge);
  card.append(coverLink, body);
  return card;
}

export function createSkeletonCard() {
  const card = makeNode("article", "book-card book-card-skeleton");
  const cover = makeNode("div", "skeleton-cover skeleton");
  const body = makeNode("div", "book-card-body");
  body.append(makeNode("span", "skeleton-line skeleton"), makeNode("span", "skeleton-line skeleton"), makeNode("span", "skeleton-pill skeleton"));
  card.append(cover, body);
  card.setAttribute("aria-hidden", "true");
  return card;
}
