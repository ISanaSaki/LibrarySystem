const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const numberFormatter = new Intl.NumberFormat("fa-IR");
let revealObserver = null;

function finishCounter(element, target) {
  element.textContent = numberFormatter.format(target);
  element.removeAttribute("aria-live");
  element.dataset.countStarted = "true";
}

function startCounter(element) {
  if (element.dataset.countStarted === "true") return;
  const target = Number(element.dataset.countTarget);
  if (!Number.isFinite(target)) return;
  if (reducedMotion.matches || typeof requestAnimationFrame !== "function") {
    finishCounter(element, target);
    return;
  }

  element.dataset.countStarted = "true";
  element.setAttribute("aria-live", "off");
  const startedAt = performance.now();
  const duration = 950;
  const frame = (now) => {
    if (reducedMotion.matches) {
      finishCounter(element, target);
      return;
    }
    const progress = Math.min((now - startedAt) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    element.textContent = numberFormatter.format(Math.round(target * eased));
    if (progress < 1) requestAnimationFrame(frame);
    else finishCounter(element, target);
  };
  requestAnimationFrame(frame);
}

export function animateCounter(element, value) {
  const target = Number(value);
  if (!element || !Number.isFinite(target)) return;
  element.dataset.countTarget = String(Math.max(0, target));
  element.setAttribute("aria-label", numberFormatter.format(target));
  element.classList.remove("skeleton");
  element.textContent = numberFormatter.format(0);
  const revealHost = element.closest("[data-reveal]");
  if (!revealHost || revealHost.classList.contains("is-visible") || reducedMotion.matches || !revealObserver) {
    startCounter(element);
  }
}

export function revealElement(element, index = 0) {
  if (!(element instanceof Element) || element.hasAttribute("data-reveal")) return;
  element.dataset.reveal = "";
  element.style.setProperty("--reveal-delay", `${Math.min(index, 6) * 65}ms`);
  if (reducedMotion.matches || !revealObserver) {
    element.classList.add("is-visible");
    element.querySelectorAll("[data-count-target]").forEach(startCounter);
    return;
  }
  revealObserver.observe(element);
}

export function initMotion() {
  const revealSelector = [
    ".hero-copy > *", ".hero-art", ".section-heading", ".stat-card", ".admin-stat",
    ".closing-note", ".page-heading", ".filters", ".books-grid", ".form-card",
    ".detail-layout", ".panel-grid", ".panel-card", ".empty-panel", ".error-panel",
    ".loan-item", ".book-card", ".author-book-row", ".admin-book-row",
  ].join(", ");

  if ("IntersectionObserver" in window && !reducedMotion.matches) {
    revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-visible");
        entry.target.querySelectorAll("[data-count-target]").forEach(startCounter);
        if (entry.target.matches("[data-count-target]")) startCounter(entry.target);
        observer.unobserve(entry.target);
      });
    }, { threshold: 0.08, rootMargin: "0px 0px -24px 0px" });
  }

  document.querySelectorAll(revealSelector).forEach((element, index) => revealElement(element, index % 7));
  if ("MutationObserver" in window && document.body) {
    const additions = new MutationObserver((records) => {
      records.forEach((record) => record.addedNodes.forEach((node, index) => {
        if (!(node instanceof Element)) return;
        if (node.matches(revealSelector)) revealElement(node, index % 7);
        node.querySelectorAll(revealSelector).forEach((element, index) => revealElement(element, index % 7));
      }));
    });
    additions.observe(document.body, { childList: true, subtree: true });
  }
}
